import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
import numpy as np
import playaudio, build as B
BPM = 92
def sfx(a, SC):
    for l in ('l12', 'l14', 'l16', 'l18'): a.buzz(SC[l][0]-.03, .18)
    a.ping(SC['l12'][0]-.1, .25)
    a.add(a.tone(70, 2.0, .25, 1.4), SC['cut'][1])
    a.boom(SC['black'][0]-.1, .3); a.bell(SC['title'][0], .4)
playaudio.mix(B.NS, HERE, sfx, bpm=BPM)
