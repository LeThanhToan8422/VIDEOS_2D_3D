"""Kiểm nội dung một tập cho điều phối: kiểm máy riêng của series (đủ Short, độ dài...) rồi Claude xem hình.
Ghi một báo cáo vào qa_reports. Mã 0 = đã chấm (đạt hay không nằm trong báo cáo), 75 = hết hạn mức, để sau."""
import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path[:0] = [str(_a/'engine'), str(_a)]; break
import paths, autopub, visual, quota
from core import db, importer


def main(ep, con=None):
    f = paths.SERIES_DIR/'output'/f'{ep}_FULL.mp4'
    quota.guard()
    bad = autopub.problems(ep, look=False)
    seen = None if bad else visual.review(ep, print)                 # máy đo hỏng thì khỏi tốn token
    passed = not bad and not any(x.get('muc_do') == 'nang' for x in seen['loi'])
    score = None if bad else seen['diem']
    con = con or db.connect()
    with db.tx(con):
        con.execute('INSERT INTO qa_reports VALUES(?,?,?,?,?,?,?,?)', (db.new_id(), f'{paths.SERIES}:{ep}', int(passed), score,
                    db.dumps({'sha256': importer.sha256(f), 'machine': bad, 'visual': seen and seen['loi']}), 'qa.content', visual.MODEL, db.now()))
        db.audit(con, 'qa.content', 'qa.report', f'{paths.SERIES}:{ep}', after={'passed': passed, 'score': score})
    print(ep, score, 'ĐẠT' if passed else 'KHÔNG ĐẠT')


if __name__ == '__main__':
    try: main(sys.argv[1])
    except quota.Paused as e: print(e); sys.exit(75)
