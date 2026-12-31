"""Kho video công khai trên GitHub Release: máy nhà đẩy lên, máy đăng tải về."""
import pathlib
import requests
from core.publishing import channel as ch

REPO = ch.CFG['repo']; TAG = ch.CFG['release_tag']


def asset_name(rel, se):
    """mọi series dùng chung một Release: thêm mã series để ep01 không đè nhau"""
    return se.id + '__' + rel.replace('\\', '/').replace('/', '__')


def asset_url(rel, se): return f'https://github.com/{REPO}/releases/download/{TAG}/{asset_name(rel, se)}'


def gh(method, url, **kw):
    h = {'Authorization': 'Bearer ' + ch.secret('github')['token'], 'Accept': 'application/vnd.github+json'}; h.update(kw.pop('headers', {}))
    return requests.request(method, url, headers=h, timeout=kw.pop('timeout', 120), **kw)


def release():
    r = gh('GET', f'https://api.github.com/repos/{REPO}/releases/tags/{TAG}')
    if r.status_code == 404:
        r = gh('POST', f'https://api.github.com/repos/{REPO}/releases', json={'tag_name': TAG, 'name': 'Video', 'prerelease': True, 'body': 'Video cho GitHub Actions đăng bài.'})
    r.raise_for_status()
    j = r.json(); return j['id'], j['upload_url'].split('{')[0]


def assets(rid):
    have = {}; pg = 1
    while True:
        r = gh('GET', f'https://api.github.com/repos/{REPO}/releases/{rid}/assets?per_page=100&page={pg}'); r.raise_for_status()
        page = r.json()
        if not page: return have
        have.update({x['name']: x for x in page}); pg += 1


def push(se, eps=None, dry=False):
    if not se.ok: raise SystemExit(f'Series "{se.name}" chưa được duyệt để đăng (series.json: "publish" chưa là "tu_dong"). Không tải video lên Release công khai.')
    bare = sorted({it['ep'] for it in ch.items(se) if (not eps or it['ep'] in eps) and se.lacks_keywords(it['ep'])})
    if bare: raise SystemExit(f'Chưa có từ khoá (publish/keywords.json) cho: {", ".join(bare)}. Không đẩy.')
    man = se.manifest(); rid, up = release(); have = assets(rid)
    for it in ch.items(se):
        if eps and it['ep'] not in eps: continue
        f = se.dir/it['file']
        if not f.exists(): continue
        name = asset_name(it['file'], se); size = f.stat().st_size; x = have.get(name)
        if x and x['size'] == size and x.get('state') == 'uploaded': man[it['file']] = size; continue      # 'starter' = lần trước tải đứt giữa chừng
        print(f'tải lên {it["file"]} ({size/1e6:.0f} MB)')
        if dry: continue
        if x: gh('DELETE', f"https://api.github.com/repos/{REPO}/releases/assets/{x['id']}").raise_for_status()
        with open(f, 'rb') as fh:
            r = gh('POST', f'{up}?name={name}', data=fh, headers={'Content-Type': 'video/mp4'}, timeout=3600)
        r.raise_for_status()
        if r.json().get('state') != 'uploaded': raise RuntimeError(f'{it["file"]}: GitHub chưa nhận đủ file')
        man[it['file']] = size; se.save('manifest.json', man)
    if dry: print('(chạy thử, không ghi gì)'); return
    se.save('manifest.json', man); print('xong; manifest:', len(man), 'file')
    if se.id != ch.MAIN: print(f'Nhớ commit series/{se.id}/publish lên GitHub thì máy đăng mới thấy.')


def ensure(rel, se):
    f = se.dir/rel
    if f.exists(): return f
    if rel not in se.manifest(): return None
    f.parent.mkdir(parents=True, exist_ok=True); tmp = f.with_suffix('.part')
    with requests.get(asset_url(rel, se), stream=True, timeout=120) as r:
        r.raise_for_status()
        with open(tmp, 'wb') as fh:
            for block in r.iter_content(1 << 20): fh.write(block)
    tmp.replace(f); return f
