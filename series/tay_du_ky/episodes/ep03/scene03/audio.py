import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
import numpy as np
import playaudio, build as B
BPM = 100
def sfx(a, SC):
    a.boom(SC['l16'][0]+.1, .3)
    for i in range(5): a.beep(SC['l17'][0]+i*.12, 700+i*120, .06, .25)
playaudio.mix(B.NS, HERE, sfx, bpm=BPM)
