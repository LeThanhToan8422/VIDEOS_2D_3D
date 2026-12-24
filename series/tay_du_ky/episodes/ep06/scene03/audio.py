import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
import numpy as np
import playaudio, build as B
BPM = 104
def sfx(a, SC):
    a.buzz(SC['l5'][0], .8); a.boom(SC['l7'][0]+.1, .3); a.buzz(SC['l15'][0], 1.6)
    for l in ('l10', 'l12', 'l23'): a.buzz(SC[l][0]-.03, .18)
    a.ping(SC['l23'][0]+.3, .3)
playaudio.mix(B.NS, HERE, sfx, bpm=BPM)
