import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
import playaudio, build as B
BPM = 84
def sfx(a, S):
    SC = S
    a.whoosh(SC['l10'][0]-.1, .6, .1)
    for l in ('l5', 'l7', 'l9'): a.buzz(SC[l][0]-.03, .22)
    a.bell(.2, .25)
    a.add(a.tone(180, .25, .3, 12), SC['l19'][0])

playaudio.mix(B.NS, HERE, sfx, bpm=BPM)
