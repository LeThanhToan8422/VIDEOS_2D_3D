import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
import numpy as np
import playaudio, build as B
BPM = 64
def sfx(a, SC):
    a.add(a.tone(48, 6.0, .16, 1.4), 0.3); a.buzz(SC['l6'][0]-.03, .25); a.buzz(SC['l12'][0]-.03, .3)
playaudio.mix(B.NS, HERE, sfx, bpm=BPM)
