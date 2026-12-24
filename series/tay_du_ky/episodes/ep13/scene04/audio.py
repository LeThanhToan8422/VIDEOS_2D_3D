import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
import numpy as np
import playaudio, build as B
BPM = 110
def sfx(a, SC):
    a.buzz(SC['l5'][0]-.03, .2); a.boom(SC['l5'][0]+.2, .5); a.add(a.tone(60, 3.0, .12, 1.4), SC['l5'][0])
playaudio.mix(B.NS, HERE, sfx, bpm=BPM)
