"""Sinh episodes/<ep>/sceneNN/lines.py từ episodes/<ep>/spec.txt.   python gen_ep.py ep02
spec.txt:  '## sceneNN' rồi mỗi dòng  id|who|kind|phụ đề|chữ đọc (rỗng = như phụ đề)|nghỉ sau (giây)
who: m=minh w=wukong s=sys y=mys k=monk. kind: shock panic rage smug scheme joy plead confused deadpan sad dizzy sys."""
import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
ep = sys.argv[1]; W = {'m': 'minh', 'k': 'monk', 's': 'sys', 'w': 'wukong', 'y': 'mys', 'b': 'bajie', 'n': 'villager', 'g': 'granny', 'q': 'impboss', 'r': 'impscout', 'h': 'hacphong', 't': 'satang', 'z': 'wboss', 'x': 'wimp', 'l': 'bachlong', 'v': 'longve', 'p': 'tbkt', 'o': 'tquan', 'c': 'hacnha', 'u': 'bachcot', 'i': 'impb', 'f': 'fakem', 'e': 'r001', 'j': 'cuuvi', 'ng': 'ngochoang', 'qa': 'quanam', 'tv': 'thienvuong', 'hh': 'honghai', 'nm': 'nguu', 'nl': 'nhilang', 'hk': 'haotk', 'hp': 'hacphong', 'tk': 'trankha'}
REACT = {'rage': 'shock', 'smug': 'confused', 'scheme': 'confused', 'confused': 'neutral', 'joy': 'neutral', 'plead': 'neutral', 'panic': 'neutral', 'shock': 'neutral', 'sad': 'neutral', 'deadpan': 'neutral', 'sys': 'neutral', 'dizzy': 'neutral'}
secs = {}; cur = None
for ln in (paths.SERIES_DIR/'episodes'/ep/'spec.txt').read_text(encoding='utf8').splitlines():
    if ln.startswith('## '): cur = ln[3:].split()[0]; secs[cur] = []
    elif ln.strip() and not ln.startswith('#') and cur: secs[cur].append(ln)
for sc, rows in secs.items():
    D = paths.SERIES_DIR/'episodes'/ep/sc; (D/'audio'/'raw').mkdir(parents=True, exist_ok=True)
    lines, kind = [], {}
    for ln in rows:
        lid, w, k, sub, say, p = ln.split('|'); lines.append((lid, W[w], sub, say or None, float(p or .3))); kind[lid] = k
    out = '# (id, speaker, subtitle text, spoken text or None, pause_after)\nVOICE = {"minh": "Adam bựa", "monk": "Xuân Vĩnh", "sys": "Minh Đức", "wukong": "Quang Sơn", "mys": "Thiền Tâm Đức", "bajie": "Thái Sơn", "villager": "Thanh Bình", "granny": "Ngọc Linh", "impboss": "Quốc Tuấn", "impscout": "Hải Đăng", "hacphong": "Đức Trí", "satang": "Minh Triết", "wboss": "Quốc Tuấn", "wimp": "Hải Đăng", "bachlong": "Adam", "cuuvi": "Quỳnh Anh", "nguu": "Quốc Tuấn", "nhilang": "Thiện Minh", "haotk": "Hải Đăng", "trankha": "Thiện Minh", "honghai": "Xuân Vĩnh", "ngochoang": "Đức Trí", "quanam": "Mỹ Duyên", "thienvuong": "Quốc Tuấn", "longve": "Quốc Tuấn", "tbkt": "Phạm Tuyên", "tquan": "Hải Đăng", "hacnha": "Thiện Minh", "bachcot": "Ngọc Huyền", "impb": "Thanh Bình", "fakem": "Adam bựa", "r001": "Quốc Tuấn"}\nLINES = [\n'
    for l in lines: out += f' {l!r},\n'
    out += ']\nKIND = {\n'
    for i, l in enumerate(lines):
        k = kind[l[0]]; r = REACT[k]
        if l[1] == 'minh' and k in ('smug', 'scheme') and i % 3 == 0: r = 'rage'
        out += f' {l[0]!r}: {(k, r)!r},\n'
    (D/'lines.py').write_text(out + '}\n', encoding='utf8'); print(sc, len(lines))
