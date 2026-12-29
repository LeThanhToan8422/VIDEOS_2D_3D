"""Kiểm nội dung một tập cho điều phối: kiểm máy riêng của series (đủ Short, độ dài...) rồi Claude xem hình.
Ghi một báo cáo vào qa_reports. Mã 0 = đã chấm (đạt hay không nằm trong báo cáo), 75 = hết hạn mức, để sau."""
import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path[:0] = [str(_a/'engine'), str(_a)]; break
import paths, autopub, visual, quota
from core import db, importer, policy


def ask(prompt): return visual.send(prompt, [])


def main(ep, con=None):
    f = paths.SERIES_DIR/'output'/f'{ep}_FULL.mp4'
    quota.guard()
    bad = autopub.problems(ep, look=False)
    seen = None if bad else visual.review(ep, print)                 # máy đo hỏng thì khỏi tốn token
    if seen:                                                         # chữ sẽ đọc trong video: bản quyền, chính sách nền tảng
        script = next((s for s in paths.SERIES_DIR.glob(f'*MUA*/TAP_{int(ep[2:]):02d}*.md')), None)
        if script:
            seen['loi'] = seen['loi'] + [dict(x, khung='kịch bản', nhom='khac') for x in policy.review(script.read_text('utf-8'), ask)]
    passed = not bad and not any(x.get('muc_do') == 'nang' for x in seen['loi'])
    score = None if bad else seen['diem']
    con = con or db.connect()
    with db.tx(con):
        con.execute('INSERT INTO qa_reports VALUES(?,?,?,?,?,?,?,?)', (db.new_id(), f'{paths.SERIES}:{ep}', int(passed), score,
                    db.dumps({'sha256': importer.sha256(f), 'machine': bad, 'visual': seen and seen['loi'], 'rubric': visual.rubric()}), 'qa.content', visual.MODEL, db.now()))
        db.audit(con, 'qa.content', 'qa.report', f'{paths.SERIES}:{ep}', after={'passed': passed, 'score': score})
    print(ep, score, 'ĐẠT' if passed else 'KHÔNG ĐẠT')


if __name__ == '__main__':
    try: main(sys.argv[1])
    except quota.Paused as e: print(e); sys.exit(75)
