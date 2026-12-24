import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
import numpy as np
import playaudio, build as B
BPM = 96
def sfx(a, SC):
    a.add(a.tone(70, 1.2, .25, 2), 0.2)
    a.bell(SC['l5'][0], .9); a.bell(SC['l5'][0]+.5, .9); a.boom(SC['l14'][0], .4)
playaudio.mix(B.NS, HERE, sfx, bpm=BPM)
