import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
import numpy as np
import playaudio, build as B
BPM = 88
def sfx(a, SC):
    a.whoosh(SC['l2'][0], .5, .12); a.bell(SC['l20'][0]-.1, .4); a.buzz(SC['l20'][0], .18)
    a.boom(SC['sign'][0]+.9, .5)
playaudio.mix(B.NS, HERE, sfx, bpm=BPM)
