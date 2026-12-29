"""Dung san canh thoai tu episodes/<ep>/spec.txt (khong ton token). KHONG ghi de build.py da co.
    python series/tay_du_ky/tools/build_scenes.py ep21
    python series/tay_du_ky/tools/build_scenes.py ep21 --kich-ban <file.md>    # Claude chuyen kich ban thanh spec.txt (TON TOKEN)

spec.txt giong gen_ep.py, them nen o dong tieu de (va nhan vat dung nen neu can):
    ## scene01 bg=village cast=satang,bachlong
    l1|w|smug|phu de|chu doc (rong = nhu phu de)|0.3
Them tre=impscout,honghai: nhan vat do chi xuat hien khi den luot noi.
Sau do: tts_ep.py <ep> (giong) roi run_ep.py <ep> nhu moi tap. Canh danh / dao cu rieng van phai sua tay trong build.py."""
import collections, pathlib, re, subprocess, sys
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths

# ten trong kich ban -> cach dung nhan vat (lay theo cac tap da duyet)
CAST = dict(
    minh="fn=tang, R=125, kw=dict(staff=True)", wukong="fn=wukong, R=125, kw=dict(staff=False)", bajie="fn=bajie, R=125, kw=dict(rake=True)",
    satang="fn=satang, R=125, kw=dict(staff=True)", bachlong="fn=horse, R=105, kw=dict(flip=True, saddle=False)", honghai="fn=honghai, R=100",
    r001="fn=robot, R=118", trankha="fn=trankha, R=122", nguu="fn=nguu, R=125", quanam="fn=quanam, R=122", nhilang="fn=nhilang, R=125",
    haotk="fn=haotk, R=108, kw=dict(flip=True)", thienvuong="fn=thienvuong, R=125", tbkt="fn=tbkt, R=118, kw=dict(elder=True)",
    ngochoang="fn=ngochoang, R=122, dy=-120", hacphong="fn=hacphong, R=125", hacnha="fn=hacnha, R=120", bachcot="fn=bachcot, R=125, kw=dict(cup=False)",
    impboss="fn=imp, R=118, kw=dict(boss=True, club=True)", impscout="fn=imp, R=100, kw=dict(club=False)", impb="fn=imp, R=108, kw=dict(club=False)",
    villager="fn=villager, R=118", granny="fn=villager, R=112, kw=dict(shirt='#6A5A9A', granny=True, hat=False)",
    monk="fn=little_monk, R=112")

BUILD = '''"""Sinh boi tools/build_scenes.py. Duoc phep sua tay: lan sau khong bi ghi de."""
import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import lighting                                                     # dang ky anh sang cho cac nen
from characters import *
from dialogue import ease
import play, director
from lines import LINES, KIND

X0 = {x0}
TRE = {tre!r}
cfg = dict(dir=HERE, ep={ep!r}, sc={sc!r}, bg={bg!r}, feet={feet}, LINES=LINES, KIND=KIND,
  cast=dict(
{cast}),
  head=[('open', 1.0)], tail=[('end', 1.4)])


def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']
    X = S.setdefault('x', {{}}); X.update(X0)
    for w in X: S['base'][w] = dict(pose='stand')
    for w in TRE:                                                    # chua toi luot thi chua vao canh
        first = min((SC[n][0] for n, v in TL.LINFO.items() if v[0] == w and n in SC), default=0)
        if t < first-.4: S['show'].discard(w); X.pop(w, None)
    for n, v in TL.LINFO.items():                                    # qua cau System hien khi den luot no noi
        if v[0] == 'sys' and n in SC:
            a, b = SC[n][0], SC[n][1]
            S['orb'] = max(S['orb'], ease(min(1, max(0, (t-a+.45)/.5))*min(1, max(0, (b+.45-t)/.5))))
    director.cam(S, TL, t, dict(X), 1.0, 1.12, (1.0, 1.08))
    if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))


NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
'''

AUDIO = '''import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import playaudio, build as B
playaudio.mix(B.NS, HERE, lambda a, SC: None, bpm=100)
'''


def scenes(text):
    """[(ten canh, {bg, cast, feet}, [ma nguoi noi])] theo spec.txt"""
    out = []
    for ln in text.splitlines():
        if ln.startswith('## '):
            name, *opts = ln[3:].split()
            out.append((name, dict(o.split('=', 1) for o in opts if '=' in o), []))
        elif ln.strip() and not ln.startswith('#') and out: out[-1][2].append(ln.split('|')[1])
    return out


def bg_feet():
    """nen -> do cao chan hay dung nhat o cac canh da duyet; cung la danh sach nen dung duoc"""
    seen = collections.defaultdict(collections.Counter)
    for f in paths.EPISODES.glob('ep??/scene??/build.py'):
        if m := re.search(r"bg='(\w+)', feet=(\d+)", f.read_text('utf-8')): seen[m[1]][int(m[2])] += 1
    return {bg: c.most_common(1)[0][0] for bg, c in seen.items()}


def who_table():
    """ma viet tat -> ten nhan vat, doc tu gen_ep.py de khong lech nhau"""
    src = (pathlib.Path(__file__).parent/'gen_ep.py').read_text('utf-8')
    return dict(re.findall(r"'(\w+)': '(\w+)'", src.split('W = {')[1].split('}')[0]))


def build_py(ep, sc, opt, speakers):
    names = list(dict.fromkeys([n for n in speakers if n != 'sys'] + [n for n in opt.get('cast', '').split(',') if n]))
    missing = [n for n in names if n not in CAST]
    if missing: raise SystemExit(f'{sc}: chưa có cách dựng cho {", ".join(missing)} (thêm vào CAST trong build_scenes.py)')
    feet = bg_feet()
    if opt.get('bg') not in feet: raise SystemExit(f'{sc}: dòng "## {sc}" cần bg=<một trong: {", ".join(sorted(feet))}>')
    names.sort(key=lambda n: n == 'bachlong')                        # ngua dung cuoi hang (than dai)
    orb = 'sys' in speakers
    right = 1500 if orb else 1620                                    # chua cho cho qua cau
    xs = [960] if len(names) == 1 else [round(300 + i*(right-300)/(len(names)-1)) for i in range(len(names))]
    cast = [f'    {n}=dict({CAST[n]}, x={x})' for n, x in zip(names, xs)]
    if orb: cast.append('    sys=dict(fn=system_orb, x=1760, R=125, orb=True, orb_dy=-430)')
    tre = [n for n in opt.get('tre', '').split(',') if n in names]
    return BUILD.format(tre=tre, ep=ep, sc=sc, bg=opt['bg'], feet=int(opt.get('feet', feet[opt['bg']])), x0=dict(zip(names, xs)), cast=',\n'.join(cast))


# ten trong kich ban, de Claude khong gan nham (vd Duong Tang khac tieu hoa thuong)
TEN = dict(minh='Đường Tăng / Lê Minh', monk='tiểu hòa thượng (chú tiểu ở chùa, KHÔNG phải Đường Tăng)', wukong='Tôn Ngộ Không', bajie='Trư Bát Giới', satang='Sa Tăng',
           bachlong='Bạch Long Mã', sys='WESTWARD SYSTEM', honghai='Hồng Hài Nhi', trankha='Trần Kha', hacphong='Hắc Phong', r001='rô bốt R001', nguu='Ngưu Ma Vương',
           quanam='Quan Âm', nhilang='Nhị Lang Thần', haotk='Hao Thiên Khuyển', thienvuong='Thiên Vương', tbkt='Thái Bạch Kim Tinh', ngochoang='Ngọc Hoàng', hacnha='Hắc Nha',
           bachcot='Bạch Cốt Tinh', impboss='đầu lĩnh tiểu yêu', impscout='tiểu yêu do thám', impb='tiểu yêu', villager='dân làng', granny='bà lão')
KINDS = 'shock panic rage smug scheme joy plead confused deadpan sad dizzy sys'.split()
PROMPT = """Chuyển kịch bản hoạt hình dưới đây thành file spec để máy dựng. Chỉ trả về nội dung file, không giải thích, không rào ```.

Định dạng:
## scene01 bg=<nền> cast=<nhân vật có mặt nhưng không nói, cách nhau dấu phẩy> tre=<nhân vật vào giữa cảnh>
id|người nói|cảm xúc|phụ đề|chữ đọc|nghỉ sau (giây)

Quy tắc:
- Mỗi CẢNH trong kịch bản là một "## sceneNN" (01, 02, ...). cast= và tre= bỏ đi nếu không cần.
- id chạy l1, l2, ... trong từng cảnh. Mỗi câu thoại dài hơn 20 từ thì tách thành nhiều dòng.
- Phụ đề giữ NGUYÊN VĂN lời thoại, không thêm bớt từ, không dùng dấu |.
- "chữ đọc" để trống, trừ khi có số, ký hiệu, tiếng Anh cần viết ra cách đọc.
- Nghỉ sau: .3 bình thường, .5 đến .8 sau câu gây cười hoặc cuối cảnh.
- Bỏ chỉ dẫn sân khấu, chỉ lấy lời thoại.
- bg chọn đúng một trong: {bgs}
- người nói (và cast=, tre=) viết đúng tên bên trái dấu bằng: {codes}
- cảm xúc chọn một trong: {kinds} (System luôn là sys, người khác không bao giờ là sys)

KỊCH BẢN:
{script}
"""


def norm(t): return ' '.join(re.sub(r'[^\w\s]', ' ', t.lower()).split())


# nhan "TEN:" trong kich ban -> nhan vat (xet theo thu tu, tu khoa dai truoc)
LABEL = (('tiểu hòa thượng', 'monk'), ('đường tăng', 'minh'), ('lê minh', 'minh'), ('ngộ không', 'wukong'), ('bát giới', 'bajie'), ('sa tăng', 'satang'), ('system', 'sys'),
         ('bạch long', 'bachlong'), ('hồng hài', 'honghai'), ('trần kha', 'trankha'), ('hắc phong', 'hacphong'), ('r001', 'r001'))


def spoken(script):
    """[(nhan vat theo nhan trong kich ban hoac None, loi thoai da chuan hoa)]"""
    out = []; who = None; on = False
    for ln in script.splitlines():
        t = ln.strip()
        if t.endswith(':') and t == t.upper() and len(t) < 40:
            who = next((w for k, w in LABEL if k in t.lower()), None); on = True; out.append((who, ''))
        elif not t: on = False
        elif on and not t.startswith('['): out[-1] = (who, (out[-1][1] + ' ' + norm(t)).strip())
    return out


def to_codes(spec):
    """spec viet bang ten -> ma viet tat cua gen_ep.py"""
    code = {}
    for k, v in who_table().items(): code.setdefault(v, k)
    out = []
    for ln in spec.splitlines():
        f = ln.split('|')
        if not ln.startswith('## ') and len(f) == 6: f[1] = code.get(f[1].strip(), f[1])
        out.append('|'.join(f))
    return '\n'.join(out) + '\n'


def fix_speakers(spec, script):
    """kịch bản ghi rõ tên người nói: spec gán khác thì lấy theo kịch bản (chỉ câu đủ dài, không nhầm được)"""
    W = who_table(); code = {}; said = spoken(script); at = 0; out = []
    for k, v in W.items(): code.setdefault(v, k)
    for ln in spec.splitlines():
        f = ln.split('|')
        if not ln.startswith('## ') and len(f) == 6 and len(norm(f[3]).split()) >= 3:
            j = next((j for j in range(at, len(said)) if norm(f[3]) in said[j][1]), None)
            if j is not None:
                at = j; who = said[j][0]
                if who and who != W.get(f[1]) and who in code and (who == 'sys') == (f[2] == 'sys'): f[1] = code[who]
        out.append('|'.join(f))
    return '\n'.join(out) + '\n'


def check_spec(spec, script):
    """(loi chan, so cau khong khop nguyen van)"""
    W = who_table(); feet = bg_feet(); errs = []; off = 0; src = norm(script); n = 0; opt = None; said = spoken(script); at = 0
    for i, ln in enumerate(spec.splitlines(), 1):
        if ln.startswith('## '):
            opt = dict(o.split('=', 1) for o in ln[3:].split()[1:] if '=' in o)
            if opt.get('bg') not in feet: errs.append(f'dòng {i}: nền không có: {opt.get("bg")}')
            errs += [f'dòng {i}: không dựng được {c}' for k in ('cast', 'tre') for c in opt.get(k, '').split(',') if c and c not in CAST]
        elif ln.strip():
            f = ln.split('|'); n += 1
            if opt is None or len(f) != 6: errs.append(f'dòng {i}: sai định dạng'); continue
            if f[1] not in W or (W[f[1]] != 'sys' and W[f[1]] not in CAST): errs.append(f'dòng {i}: không dựng được người nói "{f[1]}"')
            if f[2] not in KINDS: errs.append(f'dòng {i}: cảm xúc lạ "{f[2]}"')
            try: float(f[5])
            except ValueError: errs.append(f'dòng {i}: nghỉ sau không phải số')
            if (W.get(f[1]) == 'sys') != (f[2] == 'sys'): errs.append(f'dòng {i}: cảm xúc sys chỉ dành cho System')
            if norm(f[3]) not in src: off += 1
            j = next((j for j in range(at, len(said)) if norm(f[3]) in said[j][1]), None) if len(norm(f[3]).split()) >= 3 else None      # doi chieu nguoi noi; cau qua ngan khop lung tung nen bo qua
            if j is not None:
                at = j
                if said[j][0] and said[j][0] != W.get(f[1]): errs.append(f'dòng {i}: kịch bản ghi người nói là {said[j][0]}, spec ghi {W.get(f[1], f[1])}')
    if not n: errs.append('không có câu thoại nào')
    got = [ln[3:].split()[0] for ln in spec.splitlines() if ln.startswith('## ')]
    if got != ['scene%02d' % i for i in range(1, 9)]: errs.append(f'phải đủ scene01..scene08 đúng thứ tự, đang có {len(got)} cảnh')
    return errs, off, n


def from_script(ep, md):
    spec = paths.EPISODES/ep/'spec.txt'
    if spec.exists(): raise SystemExit(f'{spec} đã có, không ghi đè')
    import writer
    W = who_table(); script = pathlib.Path(md).read_text('utf-8')
    who = '; '.join(f'{k} = {v}' for k, v in TEN.items() if k == 'sys' or k in CAST)
    sys.path.insert(0, str(paths.ROOT))
    from core import knowledge
    notes = knowledge.brief_for(paths.SERIES)
    out = writer.ask(PROMPT.format(bgs=', '.join(sorted(bg_feet())), codes=who, kinds=' '.join(KINDS), script=script) + ('\n\n' + notes if notes else ''))
    out = to_codes('\n'.join(l for l in out.splitlines() if not l.startswith('```')))
    out = fix_speakers(out, script)
    errs, off, n = check_spec(out, script)
    spec.parent.mkdir(parents=True, exist_ok=True)
    if errs or off > n*.05:
        bad = spec.with_name('spec.loi.txt'); bad.write_text(out, 'utf-8')
        raise SystemExit(f'spec chưa đạt ({len(errs)} lỗi, {off}/{n} câu không đúng nguyên văn), lưu ở {bad}:\n' + '\n'.join(errs[:15]))
    spec.write_text(out, 'utf-8'); print(f'spec.txt: {n} câu, {off} câu không khớp nguyên văn')


def main(ep):
    spec = paths.EPISODES/ep/'spec.txt'
    if not spec.exists(): raise SystemExit(f'Chưa có {spec}')
    W = who_table(); all_ = scenes(spec.read_text('utf-8'))
    plan = [(sc, build_py(ep, sc, opt, [W[c] for c in codes])) for sc, opt, codes in all_]     # kiem het truoc khi ghi
    subprocess.run([sys.executable, '-X', 'utf8', str(pathlib.Path(__file__).parent/'gen_ep.py'), ep], check=True)
    for sc, src in plan:
        d = paths.EPISODES/ep/sc
        for name, body in (('build.py', src), ('audio.py', AUDIO)):
            f = d/name
            if f.exists(): print(f'{sc}: đã có {name}, giữ nguyên')
            else: f.write_text(body, 'utf-8'); print(f'{sc}: tạo {name}')


if __name__ == '__main__':
    if '--kich-ban' in sys.argv: from_script(sys.argv[1], sys.argv[sys.argv.index('--kich-ban')+1])
    main(sys.argv[1])
