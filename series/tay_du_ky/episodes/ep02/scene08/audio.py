import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
import numpy as np
import playaudio, build as B
BPM = 84
def sfx(a, SC):
    for l in ('l15', 'l16', 'l17', 'l18', 'l19', 'l20'): a.buzz(SC[l][0]-.03, .22)
    a.buzz(SC['l15'][0], .4); a.boom(SC['l21'][0], .5); a.add(a.tone(70, 2.5, .3, 1.2), SC['l21'][0])
    a.whoosh(SC['l30'][0]+.2, 1.2, .3); a.boom(SC['black'][0]-.1, .3)
    a.bell(SC['title'][0], .4)
playaudio.mix(B.NS, HERE, sfx, bpm=BPM)
