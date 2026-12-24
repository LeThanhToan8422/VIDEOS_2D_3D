import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
import numpy as np
import playaudio, build as B
BPM = 90
def sfx(a, SC):
    a.add(a.tone(80, 1.2, .2, 1.4), SC['l8'][0]-.5); a.boom(SC['l8'][0]-.3, .3)
    for l in ('l10', 'l11', 'l13', 'l15', 'l17', 'l18', 'l20'): a.buzz(SC[l][0]-.03, .15)
playaudio.mix(B.NS, HERE, sfx, bpm=BPM)
