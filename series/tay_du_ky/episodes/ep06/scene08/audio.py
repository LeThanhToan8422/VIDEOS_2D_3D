import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
import numpy as np
import playaudio, build as B
BPM = 84
def sfx(a, SC):
    a.add(a.tone(70, 1.6, .25, 1.4), SC['cut1'][1]); a.buzz(SC['l14'][0]-.03, .25)
    a.buzz(SC['l17'][0]-.03, .2); a.buzz(SC['l19'][0]-.03, .2); a.buzz(SC['l26'][0]-.03, .2); a.buzz(SC['l28'][0]-.03, .2)
    a.boom(SC['black'][0]-.1, .3); a.bell(SC['title'][0], .4)
playaudio.mix(B.NS, HERE, sfx, bpm=BPM)
