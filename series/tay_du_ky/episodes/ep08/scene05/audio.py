import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
import numpy as np
import playaudio, build as B
BPM = 112
def sfx(a, SC):
    a.whoosh(.3, .8, .1)
    for l in ('l7', 'l11', 'l13'): a.buzz(SC[l][0]-.03, .2)
    a.add(a.tone(60, 3.0, .15, 2.0), SC['l13'][0])
playaudio.mix(B.NS, HERE, sfx, bpm=BPM)
