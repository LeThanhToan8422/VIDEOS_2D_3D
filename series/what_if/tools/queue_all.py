"""Render several episodes one after another (detached, resumable).  python queue_all.py ep01 ep02 ...
Status: <TDK_WORK>/what_if/queue.status.txt ; per-episode log: queue_<ep>.log . Keeps the PC awake while running."""
import os, sys, pathlib, subprocess, time, json, ctypes
os.environ.setdefault('TDK_WORK', os.path.expanduser('~/tdk_work')); os.environ.update(OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1')
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import wi
W = pathlib.Path(os.environ['TDK_WORK'])/'what_if'; W.mkdir(parents=True, exist_ok=True)
ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)          # no idle sleep while the queue lives


def say(m):
    with open(W/'queue.status.txt', 'a', encoding='utf-8') as f: f.write(f"{time.strftime('%d/%m %H:%M:%S')} {m}\n")


def voiced(ep):
    for i, sc in enumerate(wi.parse(ep)[1]):
        p = wi.scene_dir(ep, i)/'audio'/'dur.json'
        if not p.exists() or set(json.loads(p.read_text())) != {x[1] for x in sc['seq'] if x[0] == 'line'}: return False
    return True


say(f'queue start pid={os.getpid()} {sys.argv[1:]}')
for ep in sys.argv[1:]:
    full = wi.SERIES/'output'/f'{ep}_FULL.mp4'
    if full.exists() and full.stat().st_mtime > (wi.SERIES/'scripts'/f'{ep}.ep').stat().st_mtime: say(f'{ep} already done'); continue
    for _ in range(360):                                            # voices may still be generating
        if voiced(ep): break
        time.sleep(30)
    if not voiced(ep): say(f'{ep} SKIPPED: voices missing'); continue
    for attempt in (1, 2):
        say(f'{ep} render start (try {attempt})')
        with open(W/f'queue_{ep}.log', 'a', encoding='utf-8') as log:
            r = subprocess.run([sys.executable, '-X', 'utf8', str(HERE/'run.py'), ep], stdout=log, stderr=subprocess.STDOUT)
        say(f'{ep} {"DONE" if r.returncode == 0 else "FAILED"}')
        if r.returncode == 0: break
say('queue finished')
