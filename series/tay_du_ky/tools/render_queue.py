"""Trinh chay hang doi render chung: moi luc DUNG mot tap, cua series nao cung duoc (core/render.py).
Lenh render cua tung series khai trong series/<ten>/series.json ("render"). Dung: tao file queue.stop."""
import os, pathlib, shutil, subprocess, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]/'engine'))
import paths, renderq, rules, guard
from core import pipeline, preview, queue, render, worker

W = renderq.W


def busy():
    """co render nao khac dang chay (ke ca chay tay) thi cho"""
    out = subprocess.run(['powershell', '-NoProfile', '-Command', "@(Get-CimInstance Win32_Process -Filter \"Name like 'python%'\" | "
                          "Where-Object {$_.CommandLine -match 'run_ep\\.py|queue_all\\.py|tools[\\\\/]run\\.py'}).Count"], capture_output=True, text=True)
    return out.stdout.strip() not in ('', '0')


def room():
    """noi quy San xuat: con du cho trong o ca o khung tam lan o chua video"""
    return min(shutil.disk_usage(p.anchor).free for p in (W, paths.ROOT)) >= rules.MIN_RENDER_GB*1e9


def step(runner, me, log=print):
    """nhan va chay toi da mot tap; tra ve (ten, xong?) hoac None"""
    with renderq.session() as con:
        render.recover(con)
        for e in renderq.names(render.jobs(con, 'QUEUED', 'RETRY_WAIT')):       # da dang trong luc cho: khong render lai
            if renderq.published(e): render.remove(con, *renderq.split(e), reason='tập đã đăng hoặc đã hẹn lịch')
        path = con.execute('PRAGMA database_list').fetchone()['file']

    def handler(payload, task):
        log(time.strftime('%H:%M:%S'), 'render', renderq.entry(payload['series'], payload['ep']), flush=True)
        runner(payload, task)

    def rendered(payload, task):
        handler(payload, task)
        full = runner.files(payload['series'], payload['ep'])[0]
        if full.exists():                                            # xếp việc kiểm kỹ thuật cho bản vừa render
            con = renderq.db.connect(path)
            try: pipeline.queue_qa(con, payload['series'], payload['ep'], int(full.stat().st_mtime))
            finally: con.close()

    checks = {'qa': pipeline.handle_qa(path, runner.series.parent)}
    with renderq.session() as con: waiting = pipeline.waiting(con)
    if waiting and worker.run_one(path, me, [pipeline.LANE], checks): return step(runner, me, log)     # kiểm xong rồi mới render tiếp
    tid = worker.run_one(path, me, [render.LANE], {'render': rendered})
    if not tid: return None
    with renderq.session() as con: row = queue.get(con, tid)
    name = renderq.names(render.jobs_of(row))[0]
    return name, row['status'] == 'SUCCEEDED'


def main(only=None):
    """only = 'ep10' hoặc 'what_if:ep06': đưa tập đó lên đầu, render xong (hoặc hỏng hẳn) thì thoát"""
    g = guard.start()                       # ưu tiên thấp + nhường máy khi bạn dùng việc khác
    if os.name == 'nt': __import__('ctypes').windll.kernel32.SetThreadExecutionState(0x80000001)      # không cho máy ngủ khi vòng render còn chạy
    me = f'render:{os.getpid()}'
    def ready(sid, ep):
        with renderq.session() as con: return preview.passed(con, paths.ROOT, sid, ep)

    runner = render.Runner(paths.ROOT, W, lambda sid, ep: renderq.published(renderq.entry(sid, ep)), ready)
    if only:
        if renderq.published(only): raise SystemExit(f'{only} đã đăng hoặc đã hẹn lịch: không render lại')
        renderq.add(only, top=True)
    while not (W/'queue.stop').exists():
        if only and only not in renderq.pending(): break
        with renderq.session() as con: checks = pipeline.waiting(con)
        if renderq.pending() or checks:
            if not room(): print(time.strftime('%H:%M:%S'), 'o dia sap day, cho', flush=True)
            elif g.state == guard.CHAY and not busy():
                done = step(runner, me)
                if done: print(time.strftime('%H:%M:%S'), 'xong' if done[1] else 'LOI', done[0], flush=True)
        time.sleep(60)


if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else None)
