import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
import numpy as np
import playaudio, build as B
BPM = 60
def sfx(a, SC):
    a.add(a.tone(523, 3.0, .08, 1.6), SC['l13'][0]-.5)
playaudio.mix(B.NS, HERE, sfx, bpm=BPM)
