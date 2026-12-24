import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
import numpy as np
import playaudio, build as B
BPM = 78
def sfx(a, SC):
    for l in ('l1', 'l3', 'l5', 'l7', 'l9', 'l11', 'l13', 'l15', 'l17', 'l19', 'l34'): a.buzz(SC[l][0]-.03, .18)
    a.bell(SC['contract'][0], .5); a.ping(SC['l34'][0], .3)
    a.boom(SC['l32'][0], .2)
playaudio.mix(B.NS, HERE, sfx, bpm=BPM)
