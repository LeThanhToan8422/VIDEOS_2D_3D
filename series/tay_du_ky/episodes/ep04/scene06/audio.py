import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
import numpy as np
import playaudio, build as B
BPM = 126
def sfx(a, SC):
    a.bell(SC['horn'][0]+1.4, .7); a.bell(SC['horn'][0]+1.9, .7); a.add(a.tone(80, 1.2, .3, 2), SC['horn'][0]+1.3)
    a.boom(SC['l7'][0], .8); a.whoosh(SC['l5'][0]+.5, 1.5, .18)
    a.boom(SC['l11'][0]+.3, .8); a.boom(SC['l14'][0]+.8, .9)
    for l in ('l13', 'l17', 'l19'): a.buzz(SC[l][0]-.03, .2)
    a.boom(SC['smash'][0]+1.3, .9); a.boom(SC['smash'][0]+1.9, 1.0); a.whoosh(SC['smash'][0]+.3, .5, .2)
playaudio.mix(B.NS, HERE, sfx, bpm=BPM)
