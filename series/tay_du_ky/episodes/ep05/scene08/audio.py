import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
import numpy as np
import playaudio, build as B
BPM = 84
def sfx(a, SC):
    a.add(a.tone(70, 1.6, .25, 1.4), SC['l7'][0]); a.buzz(SC['l9'][0]-.03, .25); a.boom(SC['l10'][0], .5); a.buzz(SC['l11'][0]-.03, .2); a.buzz(SC['l13'][0]-.03, .2)
    tt = SC['cut'][1]
    while tt < SC['black'][0]-.2:     # tieng mong ngua: 2 nhip moi buoc
        a.add(a.tone(520, .07, .5, 55), tt, .22); a.add(a.tone(260, .09, .4, 40), tt, .22); a.add(a.tone(470, .07, .5, 55), tt+.27, .17); a.add(a.tone(230, .09, .4, 40), tt+.27, .17); tt += 3.14159/5.8
    a.boom(SC['black'][0]-.1, .3); a.bell(SC['title'][0], .4)
playaudio.mix(B.NS, HERE, sfx, bpm=BPM)
