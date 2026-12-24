import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
import numpy as np
import playaudio, build as B
BPM = 108
def sfx(a, SC):
    a.boom(SC['l4'][1]+.3, .4); a.boom(SC['l9'][1], .4); a.buzz(SC['l13'][0]-.03, .2); a.boom(SC['l18'][0]-1, .5)
playaudio.mix(B.NS, HERE, sfx, bpm=BPM)
