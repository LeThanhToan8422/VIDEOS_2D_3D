"""Nghiên cứu cho vòng điều phối: họp hằng ngày (số liệu, kênh tham khảo, xu hướng, bài học, tiêu đề, xét hướng),
rồi đẩy tiêu đề mới lên để máy đăng dùng. Thoát 75 = hết hạn mức, để sau."""
import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path[:0] = [str(_a/'engine'), str(_a)]; break
import quota, meeting

if __name__ == '__main__':
    try:
        arg = sys.argv[1] if len(sys.argv) > 1 else ''
        tag = arg.split('+')[1] if '+' in arg else ''          # 'ngày+giờ' = họp đột xuất, không tính lượt họp sáng
        if not tag and not meeting.due(): sys.exit(print('hôm nay họp rồi'))
        why = ''
        if tag:
            from core import routines
            f = routines.work_dir()/'meetings'/f"{arg.split('+')[0]}_{tag}.md"
            why = f.read_text('utf-8') if f.exists() else ''
        rec = meeting.run(tag=f'_{tag}' if tag else '', why=why)
        if rec['tieu_de']:
            import control
            control.commit_origin(lambda rel, tmp: {'titles.json': meeting.PUB/'titles.json'}, 'publish: tieu de moi')
    except quota.Paused as e: print(e); sys.exit(75)
