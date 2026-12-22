import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
OUT = str(paths.work('tools_out'))
import time
from vieneu import Vieneu
t=time.time()
tts=Vieneu()
print("load",time.time()-t)
try: print(tts.list_preset_voices())
except Exception as e: print("nolist",e)
t=time.time()
a=tts.infer(text="Cuối cùng cũng xong! Tây Du Ký phiên bản AI. Đủ bộ tứ báo thủ.")
tts.save(a,OUT+"/v1.wav")
print("infer",time.time()-t, len(a))
