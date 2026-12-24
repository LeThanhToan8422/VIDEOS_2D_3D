import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
import numpy as np
import playaudio, build as B
BPM = 98
def sfx(a, SC):
    for l in ('l14', 'l16', 'l22'): a.buzz(SC[l][0]-.03, .18)
    a.ping(SC['l14'][0]-.1, .25)
    a.whoosh(SC['l24'][0], .8, .15)
playaudio.mix(B.NS, HERE, sfx, bpm=BPM)
