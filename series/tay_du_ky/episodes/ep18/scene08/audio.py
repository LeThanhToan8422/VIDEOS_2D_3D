import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
import numpy as np
import playaudio, build as B
BPM = 72
def sfx(a, SC):
    a.add(a.tone(50, 6.0, .16, 1.4), 0.3); a.buzz(SC['l8'][0]-.03, .15); a.buzz(SC['l10'][0]-.03, .2); a.buzz(SC['l15'][0]-.03, .35); a.add(a.tone(55, 2.0, .2, 1.4), SC['l15'][0])
playaudio.mix(B.NS, HERE, sfx, bpm=BPM)
