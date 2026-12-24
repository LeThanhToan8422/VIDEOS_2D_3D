import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
import numpy as np
import playaudio, build as B
BPM = 64
def sfx(a, SC):
    a.add(a.tone(392, 3.0, .04, 1.6), 0.3)
playaudio.mix(B.NS, HERE, sfx, bpm=BPM)
