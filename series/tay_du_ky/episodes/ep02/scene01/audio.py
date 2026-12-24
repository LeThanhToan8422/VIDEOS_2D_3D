import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
import numpy as np
import playaudio, build as B
BPM = 96
def sfx(a, SC):
    a.boom(.2, .15)
    for l in ('l4', 'l6'): a.buzz(SC[l][0]-.03, .2)
    a.whoosh(SC['l8'][0]-.6, .4, .08)
    a.boom(SC['l12'][0], .2)
playaudio.mix(B.NS, HERE, sfx, bpm=BPM)
