"""Manifest thống nhất của một tập: file và checksum, kịch bản, tiêu đề, bài đăng, số mới nhất. Ghi ngoài repo."""
import json
from core import analytics, db, importer


def build(con, folder, sid, ep, root=importer.ROOT):
    eid = f'{sid}:{ep}'; sd = root/'series'/sid; n = int(ep[2:])
    q = lambda sql: [dict(r) for r in con.execute(sql, (eid,))]
    def jread(f):
        try: return json.loads(f.read_text('utf-8'))
        except (OSError, ValueError): return {}
    files = [f for f in [*sd.glob(f'*MUA*/TAP_{n:02d}*.md'), *sd.glob(f'publish/thumbs/{ep}-*.jpg'), sd/'episodes'/ep/'spec.txt'] if f.is_file()]
    out = dict(episode_id=eid, built_at=db.now(), title=jread(sd/'publish'/'titles.json').get(ep), meta=jread(sd/'publish'/'meta.json').get(str(n)),
               assets=q('SELECT type, part, version, storage_uri, checksum, size, local FROM assets WHERE episode_id=? ORDER BY type, part, version'),
               files=[{'path': f.relative_to(root).as_posix(), 'sha256': importer.sha256(f), 'size': f.stat().st_size} for f in files],
               publish=q('SELECT platform, part, status, platform_post_id, url, scheduled_at, verified_at FROM publish_jobs WHERE episode_id=? ORDER BY part, platform'),
               qa=q('SELECT reviewer, gates_passed, score, created_at FROM qa_reports WHERE episode_id=? ORDER BY created_at'),
               views={p: {k: v for k, v in analytics.latest(con, p).items() if k.startswith(f'{eid}-')} for p in ('youtube', 'facebook', 'tiktok')})
    folder.mkdir(parents=True, exist_ok=True); f = folder/f'{sid}_{ep}.json'; f.write_text(json.dumps(out, ensure_ascii=False, indent=1), 'utf-8')
    return f
