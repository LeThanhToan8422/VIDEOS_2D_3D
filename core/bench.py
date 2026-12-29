"""Chấm Agent bằng bộ việc đã biết đáp án (đặc tả §25). Chạy trước khi đổi model/prompt; kém hơn mốc thì verdict WORSE: đừng đổi."""
import time
from core import db


def run(con, name, label, cases, runner):
    """cases: [(mã, đầu_vào, đáp_án_bool)]; runner(đầu_vào) -> bool. label = model + phiên bản prompt"""
    if not cases: raise ValueError('bộ chấm rỗng')
    start = time.time(); errors = 0; detail = []
    for cid, data, expected in cases:
        try: got = runner(data)
        except Exception as e:  # noqa
            errors += 1; got = None; detail.append(dict(case=cid, error=f'{type(e).__name__}: {e}'[:200])); continue
        detail.append(dict(case=cid, expected=expected, got=got))
    score = sum(d.get('got') is not None and d['got'] == d['expected'] for d in detail)/len(cases)
    base = con.execute("SELECT max(score) FROM bench_runs WHERE name=? AND verdict!='WORSE'", (name,)).fetchone()[0]
    verdict = 'BASELINE' if base is None else 'WORSE' if score < base else 'OK'
    with db.tx(con):
        con.execute('INSERT INTO bench_runs VALUES(?,?,?,?,?,?,?,?,?)', (db.new_id(), name, label, score, errors, round(time.time() - start, 1), db.dumps(detail), verdict, db.now()))
        db.audit(con, 'ceo', 'bench', name, after={'label': label, 'score': score, 'verdict': verdict})
    return dict(score=score, errors=errors, verdict=verdict, baseline=base, detail=detail)
