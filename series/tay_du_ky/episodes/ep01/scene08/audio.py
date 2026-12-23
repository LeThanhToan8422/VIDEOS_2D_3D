import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
import playaudio, build as B
BPM = 82
def sfx(a, SC):
    a.ping(SC['anomaly'][0], .25)
    for k in range(6): a.beep(SC['anomaly'][0]+.4+k*.4, 700+k*60, .1, .18)
    a.add(a.tone(70, 1.5, .6, 2), SC['black'][0]); a.buzz(SC['l14'][0]-.03, .22)

playaudio.mix(B.NS, HERE, sfx, bpm=BPM)
