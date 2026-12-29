"""Điều phối một tập đi hết dây chuyền: dựng -> render -> kiểm kỹ thuật -> kiểm nội dung -> duyệt -> đóng gói đăng.

Mỗi nhịp đọc trạng thái THẬT (file, báo cáo, sổ đăng) rồi xếp đúng một việc kế tiếp cho mỗi tập. Không giữ trạng thái riêng,
nên tắt giữa chừng rồi chạy lại vẫn đúng. Bước riêng của series khai ở series.json, khối "pipeline":
  script  : mẫu file kịch bản cần dựng tự động        built  : file cho biết tập đã dựng xong
  build, review, package : script nhận một đối số epNN. Thoát mã 0 = xong, 75 = để sau (vd hết hạn mức), khác = lỗi.
Tập đã đăng, đang giữ, hoặc đã có trên kho đăng thì không đụng tới. Tập đã có video full thì không dựng/render lại."""
import os, json, subprocess, sys
from core import actions, breaker, config, db, decisions, followup, importer, knowledge, pipeline, preview, queue, render, state
from core.publishing import channel

REVIEWER = 'qa.content'
LATER = 75
FIXES = 3                  # sửa chừng này lần vẫn không đạt thì thôi giao thêm, để sự cố nằm đó
BOSS = 'Sếp cho đăng'
DONE_STATUS = {'SCHEDULED', 'PUBLISHED', 'ANALYZING', 'COMPLETED', 'CANCELLED', 'ON_HOLD', 'REJECTED'}
CHAIN = ['SCRIPT_APPROVED', 'IN_PRODUCTION', 'QUALITY_REVIEW', 'APPROVED', 'READY_TO_PUBLISH']
STAGE_LANE = {'build': 'ai', 'preview': 'ai', 'review': 'ai', 'package': 'publish', 'research': 'ai', 'write': 'ai'}


def series_with_pipeline(root):
    for f in sorted((root/'series').glob('*/series.json')):
        cfg = json.loads(f.read_text('utf-8'))
        if cfg.get('pipeline'): yield channel.Series(f.parent.name, root/'series'), cfg['pipeline']


def report(con, eid, reviewer):
    r = con.execute('SELECT gates_passed, score, findings FROM qa_reports WHERE episode_id=? AND reviewer=? ORDER BY created_at DESC, rowid DESC LIMIT 1', (eid, reviewer)).fetchone()
    return r and (bool(r['gates_passed']), r['score'], json.loads(r['findings']))


def next_step(con, se, pipe, row, root):
    """(việc, ghi chú, trạng thái nên chuyển tới) cho một tập. việc=None nghĩa là không có gì để làm."""
    n = row['number']; ep = f'ep{n:02d}'; eid = row['episode_id']
    if row['status'] in DONE_STATUS: return None, 'đã xong hoặc đang dừng', None
    if n > pipe.get('end_at', n): return None, f'series đã dừng ở tập {pipe["end_at"]}', None
    if ep in se.held(): return None, 'đang được giữ lại', None
    entries = se.state()
    if ep in entries.get('days', {}) or any(k.startswith(ep + '-') for k in entries): return None, 'đã đăng hoặc đã hẹn lịch', None
    if f'output/{ep}_FULL.mp4' in se.manifest(): return None, 'đã ở kho đăng', None
    job = render.find(con, se.id, ep)
    live = job and job['status'] in ('QUEUED', 'RETRY_WAIT', 'RUNNING')
    waiting = (None, 'đang chờ hoặc đang render', 'IN_PRODUCTION')
    full = se.dir/'output'/f'{ep}_FULL.mp4'
    if job and job['status'] == 'RUNNING': return waiting
    if not full.exists():
        if job and job['status'] == 'DEAD_LETTER': return None, f'render hỏng nhiều lần: {job["error"]}', None
        if (se.dir/pipe['built'].format(ep=ep, n=n)).exists():
            if pipe.get('preview'):
                seen = preview.latest(con, eid)
                if not seen or seen[2].get('stamp') != preview.stamp(root, pipe['preview_inputs'], ep): return 'preview', 'chờ duyệt khung mẫu', 'IN_PRODUCTION'
                if not seen[0]: return 'blocked', f'khung mẫu không đạt (điểm {seen[1]}), cần sửa cảnh trước khi render', 'IN_PRODUCTION'
            return waiting if live else ('render', 'đã dựng xong', 'IN_PRODUCTION')
        if live: return waiting
        if pipe.get('script') and next(se.dir.glob(pipe['script'].format(ep=ep, n=n)), None): return 'build', 'kịch bản đã duyệt', 'IN_PRODUCTION'
        return None, 'chưa có cảnh và không có kịch bản tự dựng được', None
    if live: return waiting
    files = pipeline.current_report(con, eid, root)
    if files is None: return 'qa', 'video chưa kiểm kỹ thuật', 'QUALITY_REVIEW'
    if any(f['fail'] for f in files.values()): return None, 'không qua kiểm kỹ thuật', 'REVISION_REQUIRED'
    content = report(con, eid, REVIEWER)
    uri = f'series/{se.id}/output/{ep}_FULL.mp4'
    if not content or content[2].get('sha256') != files.get(uri, {}).get('sha256'): return 'review', 'chờ kiểm nội dung', 'QUALITY_REVIEW'
    passed, score, _ = content
    need = config.get(con, 'quality.floor' if config.get(con, 'quality.boss_floor') else 'quality.pass')
    own = state.bar(root, se.id); need = max(need, own)
    if not passed or score is None or score < need: return None, f'kiểm nội dung không đạt (điểm {score})', 'REVISION_REQUIRED'
    ok = f'Sếp cho đăng nguyên trạng (điểm {score})' if score < max(config.get(con, 'quality.pass'), own) else 'đã duyệt'
    if not config.get(con, 'pipeline.auto_package'): return None, f'{ok}, chờ bật tự đóng gói đăng', 'APPROVED'
    return 'package', ok, 'APPROVED'


def plan(con, root=importer.ROOT):
    """[(series, pipe, hàng tập, việc, ghi chú, trạng thái đích)] – chỉ đọc"""
    out = []
    for se, pipe in series_with_pipeline(root):
        for row in con.execute('SELECT * FROM episodes WHERE series_id=? ORDER BY number', (se.id,)).fetchall():
            out.append((se, pipe, row, *next_step(con, se, pipe, row, root)))
    return out


def advance(con, eid, target, note):
    """đưa trạng thái tập tới đích, đi đúng từng bước của state machine"""
    now = con.execute('SELECT status FROM episodes WHERE episode_id=?', (eid,)).fetchone()['status']
    if now == target: return
    if target == 'REVISION_REQUIRED':
        if now != 'QUALITY_REVIEW': advance(con, eid, 'QUALITY_REVIEW', note)
        return state.episode(con, eid, target, 'orchestrator', note)
    if now == 'REVISION_REQUIRED':
        state.episode(con, eid, 'IN_PRODUCTION', 'orchestrator', note); now = 'IN_PRODUCTION'
    if now not in CHAIN or target not in CHAIN: return
    for step in CHAIN[CHAIN.index(now) + 1: CHAIN.index(target) + 1]:
        if step == 'APPROVED' and note.startswith(BOSS):          # luật của chủ kênh: Sếp quyết, ghi sổ
            decisions.record(con, f'approve:{eid}', 'ceo', {'ghi_chu': note}, ['đăng nguyên trạng', 'giữ lại'], 'đăng nguyên trạng', note, 'người xem vẫn hiểu được tập', review_days=7)
            state.episode(con, eid, step, 'ceo', note)
        else: state.episode(con, eid, step, 'orchestrator', note)


def faults(con, root, se, row, target):
    """(dấu của lần không đạt, [lỗi cụ thể]) lấy từ báo cáo đã ghi"""
    eid = row['episode_id']
    if target != 'REVISION_REQUIRED':
        seen = preview.latest(con, eid); found = seen[2] if seen else {}
        return found.get('stamp', 'khung'), [f"{x.get('khung', '')} {x.get('mo_ta', '')}".strip() for x in found.get('loi', []) if isinstance(x, dict)]
    files = pipeline.current_report(con, eid, root) or {}
    bad = [f'{uri.rsplit("/", 1)[-1]}: {x}' for uri, f in files.items() for x in f.get('fail', [])]
    content = report(con, eid, REVIEWER)
    return 'full', bad or [str(x.get('mo_ta', '')) for x in (content[2].get('visual') if content else None) or [] if isinstance(x, dict)]


def assign_fix(con, root, se, row, target, note):
    """tập không đạt thì có người sửa. Chưa có video full: sửa cảnh. Đã có: không render lại, sửa để tập sau không bị"""
    eid = row['episode_id']; ep = f"ep{row['number']:02d}"; head = f'{followup.FIX}{eid}:'
    mark, bad = faults(con, root, se, row, target)
    if con.execute('SELECT count(*) FROM actions WHERE key LIKE ? AND key!=?', (head + '%', head + mark)).fetchone()[0] >= FIXES: return
    if mark == 'full': what = f'[P1] {se.id} {ep} {note}. KHÔNG dựng/render lại {ep} (đã có video full): sửa engine/ hoặc lời dặn để các tập SAU không bị.'
    else: what = f'[P1] {se.id} {ep} {note}. Sửa cảnh ở series/{se.id}/{ep}/ hoặc engine/ (chưa có video full).'
    actions.add(con, head + mark, (what + (' Lỗi: ' + '; '.join(bad) if bad else ''))[:600], 'engineer', days=2)


def close_fixes(con, eid, note):
    for r in con.execute("SELECT key FROM actions WHERE status='OPEN' AND key LIKE ?", (f'{followup.FIX}{eid}:%',)).fetchall(): actions.close(con, r['key'], note)


def tick(con, root=importer.ROOT, only=None):
    """xếp việc cho các tập. Dựng và đóng gói mỗi lúc một tập, theo thứ tự số tập. only: chỉ lo một episode_id. Trả về [(tập, việc)] mới xếp."""
    if config.get(con, 'queue.mode') != 'RUN': return []
    importer.run(con, root)
    knowledge.ingest(con)
    new = []; busy = {r['type'] for r in con.execute("SELECT type FROM tasks WHERE status IN ('QUEUED','RETRY_WAIT','RUNNING')")}
    for se, pipe, row, step, note, target in plan(con, root):
        eid = row['episode_id']; ep = f"ep{row['number']:02d}"
        if only and eid != only: continue
        if target:
            try: advance(con, eid, target, note)
            except state.Rejected as e: db.open_incident(con, 3, 'orchestrator', eid, str(e)); continue
        if target == 'REVISION_REQUIRED' or step == 'blocked':
            db.open_incident(con, 2, 'episode', eid, note); assign_fix(con, root, se, row, target, note)      # mức 2: có họp ngay
        else:
            db.resolve_incident(con, 'episode', eid, note)
            if step in ('render', 'package') or target == 'APPROVED': close_fixes(con, eid, f'tập đã qua: {note}')
        if not step or step == 'blocked': continue
        if step == 'render':
            render.add(con, se.id, ep, actor='orchestrator'); new.append((eid, step)); continue
        if step in ('build', 'preview', 'package') and step in busy: continue
        full = se.dir/'output'/f'{ep}_FULL.mp4'
        stamp = int(full.stat().st_mtime) if full.exists() else 0
        if step == 'preview': stamp = preview.stamp(root, pipe['preview_inputs'], ep)
        if step == 'qa': tid, created = pipeline.queue_qa(con, se.id, ep, stamp)
        else: tid, created = queue.enqueue(con, step, {'series': se.id, 'ep': ep}, f'{step}:{se.id}:{ep}:{stamp}', lane=STAGE_LANE[step], actor='orchestrator')
        if created:
            new.append((eid, step)); busy.add(step)
        elif queue.get(con, tid)['status'] == 'SUCCEEDED':           # báo xong mà chưa có kết quả: không tự lặp, báo để xem
            db.open_incident(con, 3, 'orchestrator', eid, f'việc {step} báo xong nhưng không thấy kết quả')
    return new


def daily(con, root, now):
    """việc mỗi ngày của series (nghiên cứu, viết tập mới): sau giờ họp, mỗi ngày một việc mỗi loại. Trả về việc mới xếp"""
    if config.get(con, 'queue.mode') != 'RUN' or now.strftime('%H:%M') < config.get(con, 'meeting.time'): return []
    new = []
    for se, pipe in series_with_pipeline(root):
        for stage in ('research', 'write'):
            if stage not in pipe or pipe.get('end_at'): continue          # series đã chốt tập cuối: không nghiên cứu, không viết thêm
            day = now.date().isoformat()
            if queue.enqueue(con, stage, {'series': se.id, 'ep': day}, f'{stage}:{se.id}:{day}', lane=STAGE_LANE[stage], actor='orchestrator')[1]: new.append((se.id, stage))
    return new


def live(con, only):
    """còn việc nào đang chờ/chạy cho chế độ một tập không (kể cả render của đúng tập đó)"""
    sid, ep = only.split(':')
    job = render.find(con, sid, ep)
    if job and job['status'] in render.LIVE: return True
    return bool(con.execute("SELECT count(*) FROM tasks WHERE lane IN ('ai','publish','cpu') AND status IN ('QUEUED','RETRY_WAIT','RUNNING')").fetchone()[0])


def command(root, stage, run=subprocess.run, path=None):
    """handler chạy script của series cho một bước. path: database để ngắt mạch khi Claude lỗi liên tiếp"""
    provider = 'claude' if STAGE_LANE.get(stage) == 'ai' else 'github'
    def circuit(act, *a):
        if not path: return 0
        con = db.connect(path)
        try: return act(con, provider, *a)
        finally: con.close()
    def handler(payload, task):
        rest = circuit(breaker.wait)
        if rest: raise queue.Later(rest, f'{provider} đang nghỉ vì lỗi liên tiếp')
        sd = root/'series'/payload['series']
        script = sd/json.loads((sd/'series.json').read_text('utf-8'))['pipeline'][stage]
        r = run([sys.executable, '-X', 'utf8', str(script), payload['ep']], capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=6*3600,
                env={**os.environ, 'CHILL_EPISODE': f"{payload['series']}:{payload['ep']}"})
        if r.returncode == LATER: raise queue.Later(3600, (r.stdout or '').strip()[-200:] or 'để sau')
        if r.returncode:
            why = (r.stderr or r.stdout or f'thoát mã {r.returncode}').strip()[-400:]
            circuit(breaker.fail, why); raise RuntimeError(why)
        circuit(breaker.ok)
    return handler


def handlers(path, root=importer.ROOT):
    return {'qa': pipeline.handle_qa(path, root), **{s: command(root, s, path=path) for s in STAGE_LANE}}
