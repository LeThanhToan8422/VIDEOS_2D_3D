import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
import pathlib
HERE = pathlib.Path(__file__).resolve().parent
AUD = str(HERE/'audio')
import json, numpy as np
from vieneu import Vieneu
t = Vieneu()
vs = t.list_preset_voices(); print(vs)
LINES = [
 ('m1', 'Được rồi! Chỉ cần thêm một dòng code nữa là hoàn thành!'),
 ('m2', 'Cuối cùng cũng xong! Tây Du Ký phiên bản AI. Đủ bộ tứ báo thủ.'),
 ('m3', 'Đường Tăng đúng là nhân vật có số hưởng. Đi đâu cũng có yêu quái bắt, đồ đệ thì đánh nhau, cuối cùng mình chỉ việc ngồi khóc.'),
 ('m4', 'Nếu tao mà xuyên vào cái thế giới này, tao sẽ cải tổ toàn bộ. Yêu quái nào bắt người? Cho nó điền đơn đăng ký kinh doanh. Thiên Đình nào gây khó dễ? Tao kiện lên tận Ngọc Hoàng!'),
 ('m5', 'Ủa? Cái đéo gì đây?'),
 ('m6', 'Thoát! Thoát ra! Ê, ai đang chạy chương trình này?!'),
 ('m7', 'Khoan! Tao chưa đồng ý điều khoản sử dụng!'),
 ('m8', 'Mẹ ơiiiiiii!'),
]
import sys
voice = sys.argv[1] if len(sys.argv) > 1 else None
for k, txt in LINES:
    a = t.infer(text=txt, voice=voice) if voice else t.infer(text=txt)
    t.save(a, f'{AUD}/s1_{k}.wav'); print(k, len(a)/24000)
