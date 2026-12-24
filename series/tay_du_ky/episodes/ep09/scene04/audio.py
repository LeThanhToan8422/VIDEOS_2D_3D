import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
import numpy as np
import playaudio, build as B
BPM = 104
def sfx(a, SC):
    a.boom(SC['l12'][0]-.4, .4); a.buzz(SC['l12'][0]-.03, .2); a.buzz(SC['l15'][0]-.03, .2)
playaudio.mix(B.NS, HERE, sfx, bpm=BPM)
