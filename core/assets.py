"""Đối chiếu từng video với bản trên GitHub Release bằng SHA-256 (GitHub trả sẵn digest, không phải tải về).
Video chủ kênh cho xoá ghi ở series/<mã>/publish/removed.json ({đường dẫn trong series: lý do}): không còn bản nào thì không phải sự cố."""
import json
from core import db, importer
from core.publishing import channel, media


def remote_assets():
    """{tên file trên Release: (size, sha256 hoặc None)}"""
    rid, _ = media.release()
    return {n: (x['size'], (x.get('digest') or '').removeprefix('sha256:') or None) for n, x in media.assets(rid).items() if x.get('state') == 'uploaded'}


def removed(root, sid):
    try: return json.loads((root/'series'/sid/'publish'/'removed.json').read_text('utf-8'))
    except (OSError, ValueError): return {}


def verify(con, remote, root=importer.ROOT):
    """trả về {kết quả: [uri]}. File chỉ còn trên Release thì ghi checksum lấy từ GitHub để còn truy vết được."""
    out = {k: [] for k in ('khop', 'lech', 'chi_tren_may', 'chi_tren_release', 'mat', 'khong_so_duoc', 'da_xoa')}
    for r in con.execute('SELECT * FROM assets ORDER BY storage_uri').fetchall():
        sid, rel = r['storage_uri'].removeprefix('series/').split('/', 1)
        there = remote.get(media.asset_name(rel, channel.Series(sid, root/'series')))
        f = root/r['storage_uri']; here = importer.sha256(f) if f.exists() else None
        if here and not there: kind = 'chi_tren_may'
        elif there and not here: kind = 'chi_tren_release'
        elif not here: kind = 'da_xoa' if rel in removed(root, sid) else 'mat'
        elif there[1] is None: kind = 'khong_so_duoc' if there[0] == f.stat().st_size else 'lech'
        else: kind = 'khop' if there[1] == here else 'lech'
        out[kind].append(r['storage_uri'])
        sha = here or (there and there[1])
        if sha: con.execute('UPDATE assets SET checksum=? WHERE asset_id=?', (sha, r['asset_id']))
        if kind in ('lech', 'mat'): db.open_incident(con, 3, 'asset', r['storage_uri'], 'bản trên máy khác bản trên Release' if kind == 'lech' else 'không còn bản nào')
        else: db.resolve_incident(con, 'asset', r['storage_uri'], f'đối chiếu lại: {kind}')
    return out
