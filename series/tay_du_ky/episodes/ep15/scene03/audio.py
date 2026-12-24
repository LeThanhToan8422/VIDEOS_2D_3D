import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
import numpy as np
import playaudio, build as B
BPM = 84
def sfx(a, SC):
    a.buzz(SC['l6'][0]-.03, .2); a.boom(SC['l9'][0]+.2, .6); a.add(a.tone(55, 3.0, .15, 1.4), SC['l9'][0])
playaudio.mix(B.NS, HERE, sfx, bpm=BPM)
