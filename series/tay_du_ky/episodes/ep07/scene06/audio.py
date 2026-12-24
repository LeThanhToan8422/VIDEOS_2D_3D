import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
import numpy as np
import playaudio, build as B
BPM = 104
def sfx(a, SC):
    a.boom(.3, .5); a.boom(SC['l7'][0]-.1, .3); a.boom(SC['l11'][1], .4); a.whoosh(SC['l21'][0], .5, .12); a.boom(SC['l21'][0]+.5, .4)
playaudio.mix(B.NS, HERE, sfx, bpm=BPM)
