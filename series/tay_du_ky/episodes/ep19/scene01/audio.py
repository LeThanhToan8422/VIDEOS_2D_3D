import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
import numpy as np
import playaudio, build as B
BPM = 70
def sfx(a, SC):
    a.add(a.tone(50, 6.0, .1, 1.4), 0.3); a.buzz(SC['l5'][0]-.03, .2); a.buzz(SC['l7'][0]-.03, .2); a.buzz(SC['l13'][0]-.03, .2)
playaudio.mix(B.NS, HERE, sfx, bpm=BPM)
