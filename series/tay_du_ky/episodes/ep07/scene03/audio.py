import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
import numpy as np
import playaudio, build as B
BPM = 84
def sfx(a, SC):
    a.add(a.tone(70, 1.6, .22, 1.4), 0.2); a.buzz(SC['l5'][0]-.03, .2); a.boom(SC['l22'][0], .4); a.boom(SC['l23'][0], .5); a.whoosh(SC['l18'][0]+.3, .5, .12)
playaudio.mix(B.NS, HERE, sfx, bpm=BPM)
