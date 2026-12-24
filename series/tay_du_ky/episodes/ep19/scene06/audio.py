import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
import numpy as np
import playaudio, build as B
BPM = 124
def sfx(a, SC):
    a.boom(SC['l1'][0], .35); a.boom(SC['l5'][0]+.3, .4); a.buzz(SC['l14'][0]-.03, .3); a.add(a.tone(70, 1.4, .15, 1.4), SC['l15'][0])
playaudio.mix(B.NS, HERE, sfx, bpm=BPM)
