import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
import numpy as np
import playaudio, build as B
BPM = 116
def sfx(a, SC):
    a.buzz(SC['l4'][0]-.03, .2); a.boom(SC['l10'][0], .5); a.boom(SC['l12'][0], .45); a.buzz(SC['l13'][0]-.03, .25); a.buzz(SC['l15'][0]-.03, .25)
playaudio.mix(B.NS, HERE, sfx, bpm=BPM)
