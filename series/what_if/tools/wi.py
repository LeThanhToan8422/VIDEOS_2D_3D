"""What If - shared: episode script (.ep) parser, voices, folders. Pure python (also imported by the TTS venv)."""
import pathlib, re

SERIES = pathlib.Path(__file__).resolve().parents[1]

# local VieNeu preset voices (proposed, not yet confirmed by the user)
VOICE = dict(nar='Hải Đăng', peter='Hải Đăng', mia='Trúc Ly', bella='Ngọc Linh', yuki='Đoan Trang', vivian='Ngọc Huyền', sophie='Mai Anh',
             teacher='Thanh Bình', mom='Quỳnh Anh', other='Xuân Vĩnh', sys='Minh Đức')
WHO = dict(N='nar', P='peter', M='mia', B='bella', Y='yuki', V='vivian', S='sophie', T='teacher', E='mom', X='other', G='sys')
SAY = {'Peter': 'Pi-tơ', 'Mia': 'Mi-a', 'Bella': 'Be-la', 'Yuki': 'Du-ki', 'Vivian': 'Vi-vi-ần'}


def say_text(s):
    for a, b in SAY.items(): s = re.sub(rf'\b{a}\b', b, s)
    return s


def parse(ep):
    """-> (title, [scene]) ; scene = dict(name, bg, cast{who: x}, seq[('line', lid, who, kind, text) | ('do', cmd, args)])"""
    title, scenes = '', []
    for raw in (SERIES/'scripts'/f'{ep}.ep').read_text(encoding='utf-8').splitlines():
        s = raw.strip()
        if not s or s.startswith('#'): continue
        if s.startswith('TITLE '): title = s[6:].strip(); continue
        if s.startswith('@'):
            name, bg, cast = [x.strip() for x in s[1:].split('|')]
            scenes.append(dict(name=name, bg=bg, cast={k: int(v) for k, v in (c.split('=') for c in cast.split())}, seq=[], n=0))
            continue
        sc = scenes[-1]
        if s.startswith('!'):
            p = s[1:].split(' '); sc['seq'].append(('do', p[0], p[1:])); continue
        m = re.match(r'^([NPMBYVSTEXG]) (\w+): (.+)$', s)
        if not m: raise ValueError(f'bad line: {raw}')
        sc['n'] += 1
        sc['seq'].append(('line', f"l{sc['n']}", WHO[m[1]], m[2], m[3]))
    return title, scenes


def scene_dir(ep, i):
    d = SERIES/'episodes'/ep/f's{i:02d}'; (d/'audio'/'raw').mkdir(parents=True, exist_ok=True); return d
