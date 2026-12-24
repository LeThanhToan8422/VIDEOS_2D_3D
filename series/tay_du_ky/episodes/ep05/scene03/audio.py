import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
import numpy as np
import playaudio, build as B
BPM = 104
def sfx(a, SC):
    for l in ('l8', 'l10', 'l12', 'l22'): a.ping(SC[l][0], .25)
    a.boom(SC['l12'][0]+.2, .2)
    for l in ('l16', 'l18', 'l20', 'l34'): a.buzz(SC[l][0]-.03, .18)
playaudio.mix(B.NS, HERE, sfx, bpm=BPM)
