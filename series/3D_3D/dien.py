"""Diễn xuất theo mốc thời gian: đổi dáng có lấy đà và trả đà, người co giãn, đầu trễ theo thân, miệng theo lời.

vai = Vai([(giây, dict(pose=, expr=, turn=, mieng=, look=, manh=)), ...], seed)  — khoá sau kế thừa khoá trước.
vai.luc(t, to=None) -> đối số cho nhan_vat.draw. to = độ to tiếng nói lúc t (0..1), None = không nói thật.
mieng: None (theo nét mặt) | 'noi' | 'het' | 'cuoi' | 'mếu'."""
import math, random

CHUOI = {'noi': ('noi1', 'noi3', 'noi2', None, 'noi3', 'noi1', 'noi2'), 'het': ('o', 'noi3', 'rang', 'noi3', 'o', 'noi2'),
         'cuoi': ('cuoito', 'noi3', 'cuoito', 'noi2', 'cuoito'), 'meu': ('khoc', 'meo', 'khoc', 'o')}


def _ra(k):
    """đi quá rồi lùi về (trả đà)"""
    k = min(1.0, max(0.0, k)); c = 1.9
    return 1+(c+1)*(k-1)**3+c*(k-1)**2


class Vai:
    def __init__(self, khoa, seed=0):
        cu = dict(pose='dung', expr='vui', turn=0.0, mieng=None, look=None, manh=1.0)
        self.k = []
        for t, d in sorted(khoa, key=lambda x: x[0]):
            truoc = dict(cu); cu = dict(cu); cu.update(dict(manh=1.0)); cu.update(d)
            self.k.append((t, truoc, dict(cu)))
        self.ph = random.Random(seed).random()

    def luc(self, t, to=None):
        i = max((i for i, (a, _, _) in enumerate(self.k) if a <= t), default=0)
        a, p, n = self.k[i]; tau = max(0.0, t-a); ph = self.ph
        doi_dang = p['pose'] != n['pose']
        manh = n['manh']*(1.0 if doi_dang else .45) if i else 0.0
        co = .085*manh*math.exp(-6.5*tau)*math.cos(17*tau) if tau < .8 else 0.0          # bật lên rồi nhún lại
        if i+1 < len(self.k):                                                            # lấy đà: chùn xuống trước khi đổi
            con = self.k[i+1][0]-t
            if 0 < con < .13 and self.k[i+1][2]['pose'] != n['pose']: co -= .055*self.k[i+1][2]['manh']*math.sin(math.pi*(1-con/.13))
        nod = .11*manh*math.exp(-5*tau)*math.sin(13*tau) if tau < 1.0 else 0.0           # đầu trễ theo thân
        nod += math.sin(t*3.3+ph*9)*.022+math.sin(t*5.7+ph*4)*.012                       # không bao giờ đứng im hẳn
        turn = p['turn']+(n['turn']-p['turn'])*min(1.0, _ra(tau/.34))+math.sin(t*1.7+ph*7)*.05
        look = n['look']
        if look is None:                                                                 # mắt liếc nhanh từng nhịp
            r = random.Random(int((t+ph*3)*1.6)*7919+int(ph*1000))
            look = (turn*.8+r.uniform(-.25, .25), r.uniform(-.2, .25))
        mieng = n['mieng']
        if to is not None and to > .03: mouth = ('noi1', 'noi2', 'noi3')[min(2, int(to*3.2))]
        elif mieng: ch = CHUOI[mieng]; mouth = ch[int(t*9.5+ph*13) % len(ch)]
        else: mouth = None
        return dict(pose=(p['pose'], n['pose'], _ra(tau/.3)), expr=(p['expr'], n['expr'], min(1.0, tau/.12)),
                    turn=turn, look=look, mouth=mouth, co=co, nod=nod, phase=ph)
