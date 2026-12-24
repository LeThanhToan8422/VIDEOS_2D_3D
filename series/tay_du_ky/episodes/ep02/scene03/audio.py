import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
import numpy as np
import playaudio, build as B
BPM = 84
def sfx(a, SC):
    for l in ('l3', 'l5', 'l7', 'l9', 'l11', 'l15', 'l17', 'l19', 'l22'): a.buzz(SC[l][0]-.03, .18)
    a.ping(SC['l1'][0]-.1, .3)
    for i in range(6): a.beep(SC['l14'][0]+i*.09, 600+i*180, .08, .3)
    a.boom(SC['l14'][0], .4)
    a.buzz(SC['l20'][0], .35)
playaudio.mix(B.NS, HERE, sfx, bpm=BPM)
