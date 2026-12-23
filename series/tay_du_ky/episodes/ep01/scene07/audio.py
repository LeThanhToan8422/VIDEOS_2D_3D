import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
import numpy as np
import playaudio, build as B
BPM = 80
def sfx(a, SC):
    a.ping(SC['l1'][0]-.05, .3); a.whoosh(SC['quest'][0], .5, .1)
    for l in ('l3', 'l5', 'l7', 'l9', 'l11', 'l18'): a.buzz(SC[l][0]-.03, .22)
    a.boom(SC['l32'][0]+.2, .35); a.boom(SC['boom'][0], .9); a.add(a.noise(1.2, 3)*np.exp(-np.arange(int(1.2*48000))/48000*3)*.4, SC['boom'][0])

playaudio.mix(B.NS, HERE, sfx, bpm=BPM)
