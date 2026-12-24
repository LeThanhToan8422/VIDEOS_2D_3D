import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
import numpy as np
import playaudio, build as B
BPM = 112
def sfx(a, SC):
    for i in range(10): a.add(a.tone(60+i*8, .9, .22, 3), SC['l1'][0]+i*.6)
    a.boom(SC['burst'][0], 1.0); a.add(a.noise(1.6, 5)*np.exp(-np.arange(int(1.6*48000))/48000*2.5)*.5, SC['burst'][0])
    a.whoosh(SC['fly'][0], .6, .2); a.boom(SC['fly'][0]+1.4, .5)
    a.bell(SC['l11'][0]-.1, .5); a.ping(SC['reward'][0], .3)
    for l in ('l1', 'l3', 'l5', 'l11', 'l13'): a.buzz(SC[l][0]-.03, .18)
playaudio.mix(B.NS, HERE, sfx, bpm=BPM)
