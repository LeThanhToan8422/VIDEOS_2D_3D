import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
import numpy as np
import playaudio, build as B
BPM = 124
def sfx(a, SC):
    a.whoosh(SC['l5'][1], .6, .15); a.boom(SC['l15'][0]+.6, .5); a.boom(SC['l15'][0]+1.6, .4)
    a.bell(SC['morph'][0]+.7, .8); a.boom(SC['morph'][0]+1.0, .9); a.whoosh(SC['morph'][0]+.8, 1.2, .25); a.boom(SC['morph'][0]+1.8, .8)
playaudio.mix(B.NS, HERE, sfx, bpm=BPM)
