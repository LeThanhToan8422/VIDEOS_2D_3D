"""Cách ghép tập, dùng chung cho finalize_ep.py (ghép video) và analytics.py (đổi giây -> cảnh)."""
import itertools

XD = 0.5          # thoi luong chuyen canh (giay)
MAXS = 175.0      # moi Short toi da (gioi han YouTube 180 s)
LEAD_CUT = 0.7    # canh nao cung im 1,0 s truoc cau dau; Short bo 0,7 s do (so lieu giu chan: mat 28% o 10% dau)


def lead_cut(ep):
    """giay cat o dau moi Short. Ap tu ep11: cac tap truoc da dang hoac da dung xong theo cach cu."""
    return LEAD_CUT if int(ep[2:]) >= 11 else 0


HOOK_S = 2.0      # Short hien chu moc to trong HOOK_S giay dau
HOOK_WORDS = 5


def hook_words(text):
    """chu moc cua Short: viet hoa, toi da HOOK_WORDS tu"""
    return ' '.join(text.upper().split()[:HOOK_WORDS])


def group_shorts(D):
    """chia cac canh thanh it Short nhat (<=MAXS), do dai deu nhat. D: do dai tung canh -> (k, moc cat)"""
    n = len(D); best = None
    for k in range(1, n+1):
        for cuts in itertools.combinations(range(1, n), k-1):
            b = (0,)+cuts+(n,); L = [sum(D[b[i]:b[i+1]]) for i in range(k)]
            if max(L) <= MAXS and (best is None or (k, max(L)-min(L)) < (best[0], best[1])): best = (k, max(L)-min(L), b)
        if best: break
    return best[0], best[2]
