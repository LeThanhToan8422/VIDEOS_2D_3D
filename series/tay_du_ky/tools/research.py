"""Nghiên cứu cho vòng điều phối: họp hằng ngày (số liệu, kênh tham khảo, xu hướng, bài học, tiêu đề, xét hướng),
rồi đẩy tiêu đề mới lên để máy đăng dùng. Thoát 75 = hết hạn mức, để sau."""
import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path[:0] = [str(_a/'engine'), str(_a)]; break
import quota, meeting

if __name__ == '__main__':
    try:
        if not meeting.due(): sys.exit(print('hôm nay họp rồi'))
        rec = meeting.run()
        if rec['tieu_de']:
            import control
            control.commit_origin(lambda rel, tmp: {'titles.json': meeting.PUB/'titles.json'}, 'publish: tieu de moi')
    except quota.Paused as e: print(e); sys.exit(75)
