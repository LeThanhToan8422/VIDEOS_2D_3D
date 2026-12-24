import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
import numpy as np
import playaudio, build as B
BPM = 80
def sfx(a, SC):
    a.buzz(SC['l4'][0]-.03, .15); a.buzz(SC['l15'][0]-.03, .3); a.boom(SC['l15'][0]+.4, .5); a.add(a.tone(660, 1.6, .1, 1.6), SC['l18'][0]+.1); a.boom(SC['l18'][0]+.1, .4)
playaudio.mix(B.NS, HERE, sfx, bpm=BPM)
