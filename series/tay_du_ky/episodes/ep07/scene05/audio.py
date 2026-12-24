import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
import numpy as np
import playaudio, build as B
BPM = 100
def sfx(a, SC):
    a.whoosh(.3, .8, .1); a.boom(SC['l10'][0]-.2, .4); a.buzz(SC['l14'][0]-.03, .2); a.buzz(SC['l16'][0]-.03, .2); a.buzz(SC['l18'][0]-.03, .2); a.whoosh(SC['l19'][0]+.2, .4, .1); a.boom(SC['l19'][1]-.3, .5)
playaudio.mix(B.NS, HERE, sfx, bpm=BPM)
