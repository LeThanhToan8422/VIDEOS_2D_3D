"""Runs ON KAGGLE (Linux). Renders some scenes of one episode from the private source dataset.
kaggle_render.py fills in EP / SCENE_IDS before pushing. Output: /kaggle/working/sNN.mp4
Linux fixes are applied to the copy in /kaggle/tmp only; the repo (used by local Windows renders) is not touched."""
import os, sys, glob, shutil, subprocess, pathlib, time, re

EP = '__EP__'
SCENE_IDS = __SCENES__

src = pathlib.Path(glob.glob('/kaggle/input/**/engine/paths.py', recursive=True)[0]).parents[1]
R = pathlib.Path('/kaggle/tmp/repo'); shutil.copytree(src, R)
try:
    import cairo
except ImportError:
    subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'pycairo'], check=True)

# fonts: the Windows ones are missing here and the fallback drops Vietnamese letters -> DejaVu (ships with matplotlib)
import matplotlib
from PIL import ImageFont
TTF = pathlib.Path(matplotlib.get_data_path())/'fonts/ttf'
FD = pathlib.Path.home()/'.fonts'; FD.mkdir(exist_ok=True)
for n in ('DejaVuSans.ttf', 'DejaVuSans-Bold.ttf'): shutil.copy(TTF/n, FD/n)
rule = ''.join(f'<match target="pattern"><test name="family"><string>{f}</string></test><edit name="family" mode="assign" binding="strong"><string>DejaVu Sans</string></edit></match>' for f in ('Verdana', 'Segoe UI', 'Consolas'))
cf = pathlib.Path.home()/'.config/fontconfig'; cf.mkdir(parents=True, exist_ok=True)
(cf/'fonts.conf').write_text(f'<?xml version="1.0"?><fontconfig><include ignore_missing="yes">/etc/fonts/fonts.conf</include><dir>{FD}</dir>{rule}</fontconfig>')
subprocess.run(['fc-cache', '-f'], check=True)
for f in ('Verdana', 'Segoe UI', 'Consolas'):
    got = subprocess.check_output(['fc-match', '-f', '%{family}', f], text=True); assert 'DejaVu' in got, f'{f} -> {got}'
FONT = str(FD/'DejaVuSans-Bold.ttf'); ft = ImageFont.truetype(FONT, 40)
for ch in 'ớướầồắ': assert bytes(ft.getmask(ch)) != bytes(ft.getmask('\uffff')), f'font lacks {ch}'
print('font', FONT, 'cpus', os.cpu_count(), flush=True)


def patch(rel, old, new):
    p = R/rel; s = p.read_text(encoding='utf-8'); n = len(old.findall(s))
    assert n, f'patch target missing in {rel}'
    p.write_text(old.sub(lambda m: new, s), encoding='utf-8')


winfont = re.compile(re.escape('C:/Windows/Fonts/verdanab.ttf'))
patch('engine/dialogue.py', winfont, FONT)
patch('series/what_if/tools/run.py', winfont, FONT)
# play.main sizes its pool with a Windows API call
patch('engine/play.py', re.compile(r'import ctypes\n.*?(?=\n +print\(\'pool\')', re.S), "nproc = os.cpu_count(); m = type('M', (), dict(ap=0))")

# night lighting fix (pale faces turned white); the dataset still holds the old line
patch('series/what_if/lighting.py', re.compile(r"'dorm_night': dict\(.*?feet=930\)(?=,\s*\n)"),
      "'dorm_night': dict(lights=[((.8, -.2), (.55, .7, 1), .8), ((-.7, -.4), (.8, .6, 1), .5)], tint=((.9, .76, .8), .4), cap=.94, halo=('dark', .4, .6), feet=930)")

patch('series/what_if/lighting.py', re.compile(r"'lab': dict\(.*?feet=930\)(?=,\s*\n)"),
      "'lab': dict(lights=[((.3, -.8), (.7, .82, 1), .7)], tint=((.94, .82, .88), .32), cap=.95, halo=('dark', .36, .6), feet=930)")
patch('series/what_if/lighting.py', re.compile(r"'yuki_room': dict\(.*?feet=930\)(?=,\s*\n)"),
      "'yuki_room': dict(lights=[((.8, -.2), (.5, .85, 1), .7), ((-.8, -.2), (1, .5, .85), .6)], tint=((.95, .8, .88), .32), cap=.95, halo=('dark', .36, .6), feet=930)")

patch('series/what_if/lighting.py', re.compile(r"'castle': dict\(.*?feet=930\)(?=,\s*\n)"),
      "'castle': dict(lights=[((.6, -.5), (1, .7, .75), .7)], tint=((.99, .84, .86), .34), cap=.95, halo=('dark', .34, .6), feet=930)")

os.environ.update(TDK_WORK='/kaggle/tmp/work', TDK_SERIES='what_if', OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1')
TOOLS = R/'series/what_if/tools'
sys.argv = ['run.py', EP]
g = {'__file__': str(TOOLS/'run.py'), '__name__': 'run'}
exec(compile((TOOLS/'run.py').read_text(encoding='utf-8').split('files = [scene(i)')[0], 'run.py', 'exec'), g)

for i in SCENE_IDS:
    t = time.time(); mp4 = g['scene'](i)
    shutil.copy(mp4, f'/kaggle/working/s{i:02d}.mp4')
    print(f'TIMING {EP} s{i:02d} video {g["dur"](mp4):.1f}s render {time.time()-t:.0f}s', flush=True)
print('WORKER DONE', flush=True)
