import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
OUT = str(paths.work('tools_out'))
from vieneu import Vieneu
t = Vieneu()
CAST = {
 'minh': ('Adam bựa', 'Được rồi! Chỉ cần thêm một dòng code nữa là hoàn thành!'),
 'tang': ('Thiền Tâm Đức', 'A di đà Phật. Bần tăng hôm nay thấy trong người rất khác lạ.'),
 'wukong': ('Quang Sơn', 'Lão Tôn ta bị nhốt năm trăm năm, ai dám bắt ta đi làm công?'),
 'monk': ('Xuân Vĩnh', 'Sư phụ ơi, bánh bao nguội hết rồi ạ.'),
 'system': ('Minh Đức', 'Chào mừng ký chủ đến với hệ thống Tây Thiên.'),
}
for k, (v, txt) in CAST.items():
    a = t.infer(text=txt, voice=v); t.save(a, f'{OUT}/voices/{k}.wav'); print(k, v, len(a)/24000)
LINES = {'m1': 'Được rồi! Chỉ cần thêm một dòng code nữa là hoàn thành!',
 'm4s': 'Nếu tao mà xuyên vào cái thế giới này, tao sẽ cải tổ toàn bộ. Thiên Đình nào gây khó dễ? Tao kiện lên tận Ngọc Hoàng!',
 'm5': 'Ủa? Cái đéo gì đây?', 'm6': 'Thoát! Thoát ra! Ê, ai đang chạy chương trình này?!',
 'm7': 'Khoan! Tao chưa đồng ý điều khoản sử dụng!', 'm8': 'Mẹ ơiiiiiii!'}
for k, txt in LINES.items():
    a = t.infer(text=txt, voice='Adam bựa'); t.save(a, f'{OUT}/s1_{k}.wav'); print(k, len(a)/24000)
