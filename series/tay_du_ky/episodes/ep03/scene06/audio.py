import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
import numpy as np
import playaudio, build as B
BPM = 128
def sfx(a, SC):
    a.boom(SC['clash'][0]+1.1, .8); a.whoosh(SC['clash'][0]+.9, .4, .2)
    a.buzz(SC['l13'][0]-.03, .2)
    a.add(a.tone(60, 1.5, .3, 2), SC['l9'][0]+.6)
    a.boom(SC['smash'][0]+.8, .7); a.boom(SC['smash'][0]+1.6, 1.0)
playaudio.mix(B.NS, HERE, sfx, bpm=BPM)
