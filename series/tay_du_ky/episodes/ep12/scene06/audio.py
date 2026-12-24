import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
import numpy as np
import playaudio, build as B
BPM = 120
def sfx(a, SC):
    a.boom(SC['l3'][0]+.4, .4); a.boom(SC['l3'][0]+1.6, .4); a.whoosh(SC['l3'][0], .5, .12)
playaudio.mix(B.NS, HERE, sfx, bpm=BPM)
