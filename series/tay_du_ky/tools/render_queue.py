"""Trinh chay hang doi render chung: moi luc DUNG mot tap, cua series nao cung duoc.
Lenh render cua tung series khai trong series/<ten>/series.json ("render"). Dung: tao file queue.stop."""
import json, os, pathlib, shutil, subprocess, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]/'engine'))
import paths, renderq, rules, guard

W = renderq.W


def busy():
    """co render nao khac dang chay (ke ca chay tay) thi cho"""
    out = subprocess.run(['powershell', '-NoProfile', '-Command', "@(Get-CimInstance Win32_Process -Filter \"Name like 'python%'\" | "
                          "Where-Object {$_.CommandLine -match 'run_ep\\.py|queue_all\\.py|tools[\\\\/]run\\.py'}).Count"], capture_output=True, text=True)
    return out.stdout.strip() not in ('', '0')


def room():
    """noi quy San xuat: con du cho trong o ca o khung tam lan o chua video"""
    return min(shutil.disk_usage(p.anchor).free for p in (W, paths.ROOT)) >= rules.MIN_RENDER_GB*1e9


def run(e):
    sid, ep = renderq.split(e); sd = renderq.ALL/sid
    try: script = sd/json.loads((sd/'series.json').read_text('utf-8'))['render']
    except (OSError, ValueError, KeyError): script = None
    name = ep if sid == renderq.TDK else f'{sid}_{ep}'
    env = dict(os.environ) if sid == renderq.TDK else dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1')
    ok = False
    with open(W/f'run_{name}.log', 'a', encoding='utf-8') as log:
        if script and script.exists():
            (W/'queue.now').write_text(e)
            try:
                r = subprocess.run([sys.executable, '-X', 'utf8', str(script), ep], stdout=log, stderr=subprocess.STDOUT, env=env)
                if sid == renderq.TDK:                                                    # run_ep luon thoat 0; FULL cu con lai khong tinh la xong
                    st = W/f'run_{ep}.status.txt'; last = (st.read_text('utf-8', 'replace').strip().splitlines() or [''])[-1] if st.exists() else ''
                    ok = renderq.full(e).exists() and 'KET THUC - khong loi' in last
                else: ok = r.returncode == 0
            finally:
                (W/'queue.now').unlink(missing_ok=True)
        else: print(f'{e}: series.json khong co lenh render', file=log)
    if ok: renderq.write('render_queue.done', renderq.read('render_queue.done') + [e])
    else:
        renderq.write('render_queue.failed', renderq.read('render_queue.failed') + [e])
        if renderq.read('render_queue.failed').count(e) >= 3: renderq.write('render_queue.done', renderq.read('render_queue.done') + [e])   # hong 3 lan moi bo
    return ok


def main():
    g = guard.start()                       # ưu tiên thấp + nhường máy khi bạn dùng việc khác
    while not (W/'queue.stop').exists():
        todo = renderq.pending()
        if todo and not room(): print(time.strftime('%H:%M:%S'), 'o dia sap day, cho', flush=True)
        elif todo and g.state == guard.CHAY and not busy():
            print(time.strftime('%H:%M:%S'), 'render', todo[0], flush=True)
            print(time.strftime('%H:%M:%S'), 'xong' if run(todo[0]) else 'LOI', todo[0], flush=True)
        time.sleep(60)


if __name__ == '__main__': main()
