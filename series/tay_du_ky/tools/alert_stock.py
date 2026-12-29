"""Bao ve dien thoai/email khi kho video sap het: mo mot issue tren GitHub (GitHub tu gui thu va thong bao app).
Chay trong publish.yml moi ngay, may o nha tat van bao duoc. Kho day lai thi tu dong issue.
  python series/tay_du_ky/tools/alert_stock.py          # chi in ra, khong gui gi
  python series/tay_du_ky/tools/alert_stock.py --go     # mo / dong issue that (can GH_TOKEN, GITHUB_REPOSITORY)
"""
import datetime as dt, json, os, sys, urllib.request
import publish as P

LOW, VERY_LOW = 5, 2                     # so ngay con lai: bao / nhac lai lan nua
TITLE = 'Kho video sắp hết'
PLATS = ('youtube', 'facebook', 'tiktok')


def stock(today=None):
    """(so ngay con du video de dang, ngay cuoi, cac tap dang bi giu)"""
    today = today or dt.datetime.now(P.VN).date(); last = today; loose = 0; held = []
    for se in P.all_series():
        if not se.ok: continue
        st = se.state(); d = P.last_day(st)
        if d: last = max(last, d)
        loose += sum(1 for it in P.pending(st, PLATS, se) if not P.booked_day(st, it))
        held += sorted(P.jload(se.pub/'hold.json', {}))
    end = last + dt.timedelta(days=loose)
    return (end - today).days, end, held


def api(method, path, body=None):
    req = urllib.request.Request(f"https://api.github.com/repos/{os.environ['GITHUB_REPOSITORY']}{path}", method=method,
                                 data=json.dumps(body).encode() if body else None,
                                 headers={'Authorization': f"Bearer {os.environ['GH_TOKEN']}", 'Accept': 'application/vnd.github+json', 'User-Agent': 'stock-alert'})
    with urllib.request.urlopen(req, timeout=30) as r: return json.load(r)


def main(go):
    days, end, held = stock()
    text = f'Video đã đẩy lên chỉ đủ đăng đến **{end:%d/%m}** (còn {max(days, 0)} ngày). Mở máy, render và đẩy thêm.'
    if held: text += f"\n\nTập đang bị giữ lại: {', '.join(held)}."
    print(f'Kho: còn {days} ngày (đến {end:%d/%m}); đang giữ: {", ".join(held) or "không"}')
    if not go: return
    owner = os.environ['GITHUB_REPOSITORY'].split('/')[0]
    old = next((i for i in api('GET', '/issues?state=open&per_page=100') if i['title'] == TITLE), None)
    if days <= LOW:
        if not old: api('POST', '/issues', {'title': TITLE, 'body': f'@{owner} {text}'}); print('Đã mở issue báo.')
        elif days <= VERY_LOW and not old['comments']: api('POST', f"/issues/{old['number']}/comments", {'body': f'@{owner} Nhắc lại: {text}'}); print('Đã nhắc lại.')
    elif old:
        api('PATCH', f"/issues/{old['number']}", {'state': 'closed'}); print('Kho đã đủ, đóng issue.')


if __name__ == '__main__': main('--go' in sys.argv[1:])
