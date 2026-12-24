import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
import numpy as np
import playaudio, build as B
BPM = 100
def sfx(a, SC):
    a.boom(SC['l18'][0]+.3, .6); a.whoosh(SC['l19'][0], .8, .15)
    for l in ('l6', 'l8'): a.ping(SC[l][0], .12)
playaudio.mix(B.NS, HERE, sfx, bpm=BPM)
