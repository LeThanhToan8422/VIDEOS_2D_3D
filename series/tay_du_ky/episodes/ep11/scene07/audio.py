import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
import numpy as np
import playaudio, build as B
BPM = 88
def sfx(a, SC):
    a.boom(SC['l7'][0], .5); a.buzz(SC['l1'][0]-.03, .2); a.boom(SC['l9'][0], .4); a.buzz(SC['l10'][0]-.03, .2)
playaudio.mix(B.NS, HERE, sfx, bpm=BPM)
