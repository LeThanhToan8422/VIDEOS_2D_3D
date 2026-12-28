"""scripts/epXX.ep -> readable scripts/TAP_XX_*.md (the .ep file stays the source).  python readable.py ep02 ..."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import wi

NAME = dict(nar='PETER (dẫn)', peter='PETER', mia='MIA', bella='BELLA', yuki='YUKI', vivian='VIVIAN', sophie='SOPHIE', teacher='THẦY / BÁC BẢO VỆ', mom='MẸ', other='NGƯỜI NGOÀI', sys='HỆ THỐNG')
BG = dict(yard='Sân trường', garden='Vườn trường', cafe='Quán nước', dorm='Phòng Peter', dorm_night='Phòng Peter (đêm)', mia_room='Phòng Mia', classroom='Giảng đường', hallway='Hành lang',
          rooftop='Sân thượng', lab='Phòng thí nghiệm', infirmary='Phòng y tế', canteen='Căng tin', yuki_room='Phòng Yuki', village='Làng trong game', dungeon='Ngục tháp', castle='Trước lâu đài')

for ep in sys.argv[1:]:
    title, scenes = wi.parse(ep)
    old = list((wi.SERIES/'scripts').glob(f'TAP_{ep[2:]}_*.md'))
    out = [f'# TẬP {int(ep[2:])}: {title}', '', f'Bản đọc, tạo từ `{ep}.ep`. Muốn sửa thì sửa trong `{ep}.ep`.']
    if ep == 'ep02': out.append('Tập hoán đổi: tên người nói là **thân xác** (giọng đọc), ghi chú "(hồn …)" cho biết ai đang nói.')
    for sc in scenes:
        out += ['', f"## {sc['name']} ({BG.get(sc['bg'], sc['bg'])})", '']
        soul = {}
        for x in sc['seq']:
            if x[0] == 'line':
                who = x[2]; out.append(f"**{NAME[who]}**{f' (hồn {soul[who]})' if who in soul else ''}: {x[4]}  ")
            elif x[1] == 'tag' and x[2][1] == 'HỒN': soul[x[2][0]] = x[2][2].title()
            elif x[1] == 'tag' and x[2][1] == '-': soul.pop(x[2][0], None)
            elif x[1] == 'card': out.append(f"*[{' '.join(x[2])}]*  ")
            elif x[1] == 'skill': out.append(f"*[Chiêu: {' '.join(x[2])}]*  ")
    path = old[0] if old else wi.SERIES/'scripts'/f'TAP_{ep[2:]}.md'
    path.write_text('\n'.join(out)+'\n', encoding='utf-8'); print(path.name)
