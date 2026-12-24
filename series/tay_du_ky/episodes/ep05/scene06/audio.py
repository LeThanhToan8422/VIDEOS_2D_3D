import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
import numpy as np
import playaudio, build as B
BPM = 92
def sfx(a, SC):
    a.whoosh(SC['l3'][1], .6, .12); a.ping(SC['l18'][0], .3)
    for l in ('l14', 'l16'): a.buzz(SC[l][0]-.03, .18)
playaudio.mix(B.NS, HERE, sfx, bpm=BPM)
