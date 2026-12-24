import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
import numpy as np
import playaudio, build as B
BPM = 104
def sfx(a, SC):
    a.whoosh(SC['l12'][0]-.9, .8, .12); a.boom(SC['l12'][0], .4); a.boom(SC['l22'][0], .3)
playaudio.mix(B.NS, HERE, sfx, bpm=BPM)
