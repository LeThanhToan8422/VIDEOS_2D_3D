import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
import numpy as np
import playaudio, build as B
BPM = 100
def sfx(a, SC):
    a.whoosh(SC['l4'][0]-.4, .5, .12); a.boom(SC['l6'][0]+.7, .5); a.boom(SC['l11'][0], 1.0)
    a.buzz(SC['l11'][0]-.03, .2); a.ping(SC['l12'][0]+1.0, .3)
playaudio.mix(B.NS, HERE, sfx, bpm=BPM)
