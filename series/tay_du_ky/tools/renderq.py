"""Hang doi render CHUNG cho moi series. File nam ngoai repo (tdk_work), dinh dang cu:
  "ep10"          -> Tay Du Ky        "what_if:ep06" -> series khac
render_queue.txt (thu tu render), render_queue.done, render_queue.failed, queue.now (dang render)."""
import json
import paths

TDK = 'tay_du_ky'; W = paths.WORK.parent; ALL = paths.ROOT/'series'


def read(n): return (W/n).read_text().split() if (W/n).exists() else []
def write(n, items): (W/n).write_text(''.join(x + '\n' for x in items))
def split(e): sid, _, ep = e.rpartition(':'); return sid or TDK, ep
def entry(sid, ep): return ep if sid == TDK else f'{sid}:{ep}'
def full(e): sid, ep = split(e); return ALL/sid/'output'/f'{ep}_FULL.mp4'


def published(e):
    """noi quy: tap da dang hoac da hen lich thi KHONG render lai (dang lai se trung). Doc publish/state.json cua series."""
    sid, ep = split(e)
    try: st = json.loads((ALL/sid/'publish'/'state.json').read_text('utf-8'))
    except (OSError, ValueError): return False
    return any(isinstance(p, dict) and p.get('state') in ('uploaded', 'queued')
               for k, v in st.items() if k.startswith(ep+'-') for p in v.values())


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
