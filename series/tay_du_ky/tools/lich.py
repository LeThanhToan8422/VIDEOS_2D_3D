"""Lich dang theo thu: chon series cho mot ngay. Dung chung cho publish.py (dang that) va catalog.py (ke hoach)."""


def choose(week, weekday, queues, ok):
    """week: 7 ma series tu Thu 2; queues: ma series -> bai con cho; ok: series da duyet cho tu dang.
    Series theo lich het bai (hoac chua duyet) thi series da duyet khac bu vao."""
    want = week[weekday] if weekday < len(week) else ''
    if want in ok and queues.get(want): return want
    return next((i for i in ok if queues.get(i)), '')
