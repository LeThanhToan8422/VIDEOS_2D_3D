import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
import numpy as np
import playaudio, build as B
BPM = 60
def sfx(a, SC):
    a.add(a.tone(70, 8.0, .06, 1.6), 0.3); a.buzz(SC['l5'][0]-.03, .15); a.buzz(SC['l18'][0]-.03, .2); a.add(a.tone(52, 3.0, .15, 1.4), SC['l21'][0]-.5)
playaudio.mix(B.NS, HERE, sfx, bpm=BPM)
