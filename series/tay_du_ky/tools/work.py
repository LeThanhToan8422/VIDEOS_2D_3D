"""Dữ liệu cho bảng "Đang làm" của văn phòng: khung đang render, kịch bản đang viết, kết quả kiểm hình.
Chỉ đọc file có sẵn, không gọi Claude."""
import io, json, re, time
import paths, renderq

DRAFTS = paths.SERIES_DIR/'publish'/'drafts'; W = paths.WORK.parent
SCENES = [f'scene{i:02d}' for i in range(1, 9)]


def read(f):
    try: return f.read_text(encoding='utf-8', errors='replace')
    except OSError: return ''


def jread(f):
    try: return json.loads(read(f))
    except ValueError: return {}


def frames_of(ep, sc):
    """[(mtime, đường dẫn)] khung đã xong của một cảnh, theo thứ tự khung"""
    out = []
    for f in sorted((paths.WORK/ep/sc/'frames').glob('*.png')):
        try: st = f.stat()
        except OSError: continue
        if st.st_size > 5000: out.append((st.st_mtime, f))
    return out


def current_ep():
    now = renderq.current() or ''
    if now: return now
    recent = [f for f in W.glob('run_ep??.status.txt') if time.time() - f.stat().st_mtime < 3*3600]
    return max(recent, key=lambda f: f.stat().st_mtime).name[4:8] if recent else ''


def render():
    ep = current_ep()
    if not re.fullmatch(r'ep\d\d', ep): return dict(ep=ep) if ep else None          # series khác: chỉ biết tên tập
    text = read(W/f'run_{ep}.status.txt'); scenes = []; cur = None
    for sc in SCENES:
        lines = [l for l in text.splitlines() if f' {sc}: ' in l]
        last = lines[-1] if lines else ''
        state = 'xong' if 'XONG' in last or 'da xong' in last else 'loi' if 'FAILED' in last else 'dang' if last else 'cho'
        if state == 'dang' and cur is None: cur = sc
        scenes.append(dict(sc=sc, state=state))
    out = dict(ep=ep, scenes=scenes, scene=cur, done=0, total=0, rate=0, eta=None, frame=None, samples=[])
    if cur:
        m = re.findall(rf'{cur}: render lan \d+, da co \d+/(\d+)', text); got = frames_of(ep, cur)
        out['total'] = int(m[-1]) if m else 0; out['done'] = len(got)
        fresh = sum(t > time.time() - 300 for t, _ in got); out['rate'] = round(fresh/5, 1)
        if out['rate'] and out['total']: out['eta'] = round(max(0, out['total'] - out['done'])/out['rate'])
        ready = [(t, f) for t, f in got if time.time() - t > 3]                    # khung vừa ghi xong, không đọc dở
        if ready:
            t, f = max(ready); out['frame'] = dict(n=int(f.stem), t=int(t))
            out['samples'] = [int(ready[len(ready)*k//5][1].stem) for k in range(1, 5)]
    return out


CACHE = {}


def frame(n=None, width=640):
    """JPEG thu nhỏ của khung số n (bỏ trống: mới nhất) trong cảnh đang render"""
    r = render()
    if not r or not r.get('scene') or not r.get('frame'): return None
    f = paths.WORK/r['ep']/r['scene']/'frames'/f'{r["frame"]["n"] if n is None else int(n):05d}.png'
    if not f.exists(): return None
    key = (str(f), f.stat().st_mtime, width)
    if key not in CACHE:
        from PIL import Image
        buf = io.BytesIO()
        with Image.open(f) as im: im.convert('RGB').resize((width, width*im.height//im.width)).save(buf, 'JPEG', quality=80)
        if len(CACHE) > 20: CACHE.clear()
        CACHE[key] = buf.getvalue()
    return CACHE[key]


STEPS = [('y_tuong', 'Nghĩ ý tưởng'), ('chon', 'Chọn ý tưởng'), ('dan_y', 'Dựng dàn ý'), ('soat', 'Soát logic'), ('kich_ban', 'Viết kịch bản'), ('cham', 'Ba biên tập chấm')]


def scores(work):
    rounds = sorted({int(f.name.split('_')[1]) for f in work.glob('cham_*.json')})
    if not rounds: return {}, []
    got, fix = {}, []
    for f in work.glob(f'cham_{rounds[-1]}_*.json'):
        j = jread(f); got.update(j.get('diem') or {}); fix += j.get('can_sua') or []
    return got, fix


def writer(running):
    works = sorted((DRAFTS/'work').glob('tap*'), key=lambda p: p.stat().st_mtime) if (DRAFTS/'work').exists() else []
    if works:
        w = works[-1]; files = sorted((f for f in w.iterdir() if f.suffix in ('.md', '.json')), key=lambda f: f.stat().st_mtime)
        steps = [label for key, label in STEPS if any(f.name.startswith(key) for f in files)]
        body = ''
        for key in ('kich_ban', 'dan_y', 'chon', 'y_tuong'):
            got = [f for f in files if f.name.startswith(key)]
            if got: body = read(got[-1]); break
        diem, fix = scores(w)
        return dict(tap=int(w.name[3:]), running=running, steps=steps, text=body, diem=diem, can_sua=fix[:12])
    pend = sorted(DRAFTS.glob('TAP_*.md'))
    if not pend: return dict(running=running) if running else None
    r = jread(pend[-1].with_suffix('.json'))
    return dict(tap=int(pend[-1].name[4:6]), running=running, waiting=True, text=read(pend[-1]), diem=r.get('diem', {}), can_sua=(r.get('can_sua') or [])[:12], dat=r.get('dat', False))


def checks():
    out = []
    for f in sorted(W.glob('visual_ep??.json'), key=lambda f: f.stat().st_mtime, reverse=True)[:3]:
        j = jread(f); parts = [j[k] for k in ('full', 'shorts') if k in j]
        if not parts: continue
        loi = sorted((x for p in parts for x in p.get('loi') or []), key=lambda x: x.get('muc_do') != 'nang')
        out.append(dict(ep=f.stem[7:], diem=min(p.get('diem', 0) for p in parts), nang=sum(x.get('muc_do') == 'nang' for x in loi), loi=loi[:6]))
    return out


def snapshot(writing=False, checking=None):
    return dict(render=render(), writer=writer(writing), checks=checks(), checking=checking)
