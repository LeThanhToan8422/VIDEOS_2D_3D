import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
import numpy as np
import playaudio, build as B
BPM = 90
def sfx(a, SC):
    a.boom(SC['dive'][0]+.9, .35); a.whoosh(SC['dive'][0], .5, .12)
    a.boom(SC['l6'][0]+.3, .6); a.add(a.tone(70, .8, .3, 4), SC['l5'][0])
    for l in ('l17', 'l18'): a.buzz(SC[l][0]-.03, .18)
playaudio.mix(B.NS, HERE, sfx, bpm=BPM)
