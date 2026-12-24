import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
import numpy as np
import playaudio, build as B
BPM = 96
def sfx(a, SC):
    a.buzz(SC['l9'][0]-.03, .15); a.buzz(SC['l15'][0]-.03, .3); a.boom(SC['l16'][0], .4); a.boom(SC['l18'][0], .35)
playaudio.mix(B.NS, HERE, sfx, bpm=BPM)
