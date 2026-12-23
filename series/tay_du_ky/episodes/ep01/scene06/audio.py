import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
import playaudio, build as B
BPM = 86
def sfx(a, SC):
    for l in ('l34', 'l36'): a.buzz(SC[l][0]-.03, .22)
    a.ping(SC['panel'][0]+.05, .28); a.whoosh(SC['panel'][0], .5, .1)
    for l in ('l8', 'l20', 'l22'): a.add(a.tone(100, .3, .35, 12), SC[l][0]+.1)

playaudio.mix(B.NS, HERE, sfx, bpm=BPM)
