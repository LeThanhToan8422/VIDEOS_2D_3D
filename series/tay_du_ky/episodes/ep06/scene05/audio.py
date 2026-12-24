import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
import numpy as np
import playaudio, build as B
BPM = 112
def sfx(a, SC):
    for l in ('l2', 'l4', 'l6', 'l8', 'l10'): a.buzz(SC[l][0]-.03, .2)
    a.boom(SC['l12'][0]+.3, .4); a.whoosh(SC['l17'][1], .6, .15)
playaudio.mix(B.NS, HERE, sfx, bpm=BPM)
