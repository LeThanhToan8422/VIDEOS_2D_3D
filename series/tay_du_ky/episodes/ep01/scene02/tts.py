import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
import pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
AUD = str(HERE/'audio')
import json
from vieneu import Vieneu
from lines import *
t = Vieneu(); dur = {}
for lid, who, sub, say, p in LINES:
    a = t.infer(text=say or sub.lstrip('.'), voice=VOICE[who]); t.save(a, f'{AUD}/s2_{lid}.wav'); dur[lid] = len(a)/24000; print(lid, dur[lid], flush=True)
json.dump(dur, open(AUD+'/dur.json', 'w'))
