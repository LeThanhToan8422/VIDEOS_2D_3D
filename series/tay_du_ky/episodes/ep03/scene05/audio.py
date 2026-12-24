import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
import numpy as np
import playaudio, build as B
BPM = 112
def sfx(a, SC):
    for i in range(3): a.bell(SC['bell'][0]+i*.5, .6)
    a.whoosh(SC['l8'][0]-.1, .4, .12); a.boom(SC['l13'][0], .3)
playaudio.mix(B.NS, HERE, sfx, bpm=BPM)
