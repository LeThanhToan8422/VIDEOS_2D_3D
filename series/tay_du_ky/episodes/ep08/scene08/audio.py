import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
import numpy as np
import playaudio, build as B
BPM = 84
def sfx(a, SC):
    for l in ('l2', 'l4', 'l7', 'l9', 'l11', 'l15', 'l16'): a.buzz(SC[l][0]-.03, .15)
    a.boom(SC['black'][0]-.1, .3); a.add(a.tone(55, 2.5, .2, 1.4), SC['l25'][0]-.2); a.bell(SC['title'][0], .4)
playaudio.mix(B.NS, HERE, sfx, bpm=BPM)
