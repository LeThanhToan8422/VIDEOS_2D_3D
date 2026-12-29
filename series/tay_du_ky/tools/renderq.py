"""Hang doi render CHUNG cho moi series. File nam ngoai repo (tdk_work), dinh dang cu:
  "ep10"          -> Tay Du Ky        "what_if:ep06" -> series khac
render_queue.txt (thu tu render), render_queue.done, render_queue.failed, queue.now (dang render)."""
import json, subprocess, time
import paths

TDK = 'tay_du_ky'; W = paths.WORK.parent; ALL = paths.ROOT/'series'


def read(n): return (W/n).read_text().split() if (W/n).exists() else []
def write(n, items): (W/n).write_text(''.join(x + '\n' for x in items))
def split(e): sid, _, ep = e.rpartition(':'); return sid or TDK, ep
def entry(sid, ep): return ep if sid == TDK else f'{sid}:{ep}'
def full(e): sid, ep = split(e); return ALL/sid/'output'/f'{ep}_FULL.mp4'


_POSTED = {}                                                    # sid -> (luc doc, tap da dang)


def _posted(sid):
    """gop ban o may va ban tren origin/master: may dang bai (GitHub Actions) ghi len do, ban o may co the cu"""
    t, eps = _POSTED.get(sid, (0, None))
    if time.time() - t < 60: return eps
    texts = []
    try: texts.append((ALL/sid/'publish'/'state.json').read_text('utf-8'))
    except OSError: pass
    try:
        r = subprocess.run(['git', '-C', str(paths.ROOT), 'show', f'origin/master:series/{sid}/publish/state.json'], capture_output=True, text=True, encoding='utf-8', timeout=30)
        if not r.returncode: texts.append(r.stdout)
    except (OSError, subprocess.SubprocessError): pass
    eps = set()
    for text in texts:
        try: st = json.loads(text)
        except ValueError: continue
        eps |= {k[:4] for k, v in st.items() if k != 'days' and any(isinstance(p, dict) and p.get('state') in ('uploaded', 'queued') for p in v.values())}
    _POSTED[sid] = (time.time(), eps); return eps


def published(e):
    """noi quy: tap da dang hoac da hen lich thi KHONG render lai (dang lai se trung)"""
    sid, ep = split(e); return ep in _posted(sid)


def pending(sid=None):
    done = set(read('render_queue.done'))
    return [e for e in read('render_queue.txt') if e not in done and (sid is None or split(e)[0] == sid) and not published(e)]


def failed(sid=None):
    """da bi bo sau 3 lan hong ma van chua co video"""
    bad = set(read('render_queue.failed')) & set(read('render_queue.done'))
    return sorted(e for e in bad if not full(e).exists() and (sid is None or split(e)[0] == sid) and not published(e))


def add(e, top=False):
    for n in ('render_queue.done', 'render_queue.failed'):
        if (W/n).exists(): write(n, [x for x in read(n) if x != e])
    have = read('render_queue.txt')
    if top: write('render_queue.txt', [e] + [x for x in have if x != e])
    elif e not in have: write('render_queue.txt', have + [e])


def remove(e):
    for n in ('render_queue.txt', 'render_queue.failed'):
        if (W/n).exists(): write(n, [x for x in read(n) if x != e])


def current(): r = read('queue.now'); return r[0] if r else ''
