import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
import numpy as np
import playaudio, build as B
BPM = 100
def sfx(a, SC):
    a.boom(SC['l2'][0]+.2, .3); a.boom(SC['l4'][0]-.9, .9); a.whoosh(SC['l4'][0]-.5, .6, .15)
    a.ping(SC['l7'][0]-.1, .2)
    for l in ('l7', 'l10', 'l12', 'l14'): a.buzz(SC[l][0]-.03, .18)
    a.boom(SC['l15'][0], .2)
playaudio.mix(B.NS, HERE, sfx, bpm=BPM)
