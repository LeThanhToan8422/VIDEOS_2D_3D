import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
import playaudio, build as B
BPM = 88
def sfx(a, SC):
    a.whoosh(SC['l11'][0]-.05, .5, .1); a.add(a.tone(120, .4, .4, 8), SC['l11'][0]+.1)
    for l in ('l3', 'l5', 'l7'): a.buzz(SC[l][0]-.03, .22)
    a.ping(SC['l9'][0]-.2, .2)
    a.boom(SC['l22'][0], .35)

playaudio.mix(B.NS, HERE, sfx, bpm=BPM)
