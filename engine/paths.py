"""Central paths + sys.path setup. Every entry script starts with the 6-line bootstrap (see any build.py) then `import paths`.
Change series with env TDK_SERIES (default tay_du_ky). Heavy temp output (frames) goes to WORK, outside the repo."""
import os, sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]
SERIES = os.environ.get('TDK_SERIES', 'tay_du_ky')
SERIES_DIR = ROOT/'series'/SERIES
BG_DIR = SERIES_DIR/'assets'/'backgrounds'            # exported background layers (png + json)
EPISODES = SERIES_DIR/'episodes'
OUTPUT = SERIES_DIR/'output'
WORK = pathlib.Path(os.environ.get('TDK_WORK', str(pathlib.Path.home()/'tdk_work')))/SERIES   # frames, scratch
for p in (ROOT/'engine', SERIES_DIR, SERIES_DIR/'backgrounds'):
    if str(p) not in sys.path: sys.path.insert(0, str(p))
def work(*parts):
    p = WORK.joinpath(*parts); p.mkdir(parents=True, exist_ok=True); return p
