import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
import numpy as np
import playaudio, build as B
BPM = 90
def sfx(a, SC):
    a.add(a.tone(70, 1.2, .25, 2), 0.2)
    a.whoosh(SC['l6'][0]-.3, .7, .12); a.buzz(SC['l5'][0]-.03, .2); a.buzz(SC['l19'][0]-.03, .2)
playaudio.mix(B.NS, HERE, sfx, bpm=BPM)
