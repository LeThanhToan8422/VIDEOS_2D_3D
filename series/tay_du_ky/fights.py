"""Dan canh cac canh danh cua mua 1 (dung engine/fightfx.py). Moi ham make(TL) nhan TL, tra ve Fight; gio lay tu TL.SCHED['lN'][0].
Gan vao build.py:  import fights, fightfx  ...  fightfx.hook(S, t, TL, fights.ep08_s5)  (SAU dong cam(S, TL, ...) )"""
import fightfx

def _t(TL, l, k=0): return TL.SCHED[l][k]

def ep05_s5(TL):          # ho Bach Long: Ngo Khong dap linh Long Ve; Ngao Liet hoa rong phun nuoc o cuoi
    F = fightfx.Fight(cast_R=dict(wukong=125), by=('bajie', 'minh', 'satang', 'bachlong'))
    for w, x in (('wukong', 480), ('g1', 1560), ('g2', 1860), ('g3', 1950), ('longve', 1700), ('bachlong', 1200)): F.start(w, x)
    F.weapon('wukong', 'staff', foe='g1'); F.weapon('longve', 'spear', foe='wukong')
    t_end = F.brawl('wukong', ['g1', 'g2', 'g3', 'longve'], _t(TL, 'l15'), _t(TL, 'l20')-.2, skills=[('giant_staff', {}), ('whirl', {})])
    return F

def ep06_s6(TL):          # Hac Phong dong: Ngo Khong dap tieu yeu + Hac Nha
    F = fightfx.Fight(cast_R=dict(wukong=125), by=('minh', 'bajie', 'satang', 'bachlong'))
    for w, x in (('wukong', 560), ('hacnha', 1260), ('impscout', 1560), ('impb', 1740)): F.start(w, x)
    F.weapon('wukong', 'staff', foe='hacnha')
    F.brawl('wukong', ['impscout', 'impb', 'hacnha'], _t(TL, 'l11'), _t(TL, 'l15'), skills=[('clones', {})])
    return F

def ep08_s5(TL):          # Ngo Khong vs robot R001 (hoc cach danh)
    F = fightfx.Fight(cast_R=dict(wukong=125, r001=118), by=('minh', 'bajie', 'satang', 'bachlong'))
    F.start('wukong', 1130); F.start('r001', 1480); F.weapon('wukong', 'staff', foe='r001')
    F.brawl('wukong', ['r001'], _t(TL, 'l5'), _t(TL, 'l17'), skills=[('whirl', {}), ('giant_staff', {}), ('quake', {})])
    return F

def ep11_s4(TL):          # Hong Hai Nhi phun lua o Hoa Van Son
    F = fightfx.Fight(cast_R=dict(honghai=100, wukong=125), by=('minh', 'satang', 'bachlong', 'r001'))
    F.start('honghai', 1500); F.start('wukong', 760); F.start('bajie', 560)
    F.weapon('honghai', 'flame', foe='wukong'); F.weapon('wukong', 'staff', foe='honghai')
    F.brawl('honghai', ['wukong', 'bajie'], _t(TL, 'l1'), _t(TL, 'l9'), skills=[('fire', {}), ('fire', dict(n=4))])
    return F

def ep12_s6(TL):          # san thu thach cua Nguu Ma Vuong
    F = fightfx.Fight(cast_R=dict(wukong=125), by=('minh', 'bajie', 'r001'))
    for w, x in (('wukong', 800), ('impscout', 1280), ('impboss', 1450), ('nguu', 1680)): F.start(w, x)
    F.weapon('wukong', 'staff', foe='impscout')
    F.brawl('wukong', ['impscout', 'impboss', 'nguu'], _t(TL, 'l2'), _t(TL, 'l9'), skills=[('giant_staff', {}), ('clones', {})])
    return F

def ep14_s5(TL):          # Ngo Khong vs Nhi Lang Than (Thien Nhan mo, phan than, bay len troi)
    F = fightfx.Fight(cast_R=dict(wukong=125, nhilang=125), by=('minh', 'honghai', 'satang', 'bachlong', 'bajie'))
    F.start('wukong', 1000); F.start('nhilang', 1420)
    F.weapon('wukong', 'staff', foe='nhilang'); F.weapon('nhilang', 'spear', foe='wukong')
    F.brawl('wukong', ['nhilang'], _t(TL, 'l5'), _t(TL, 'l16'), skills=[('clones', {}), ('giant_staff', {})], sky=True)
    return F

def ep15_s7(TL):          # trong hang: dap tru dan, Hac Phong danh len
    F = fightfx.Fight(cast_R=dict(wukong=125, hacphong=125), by=('minh', 'satang', 'bachlong', 'honghai'))
    F.start('wukong', 1330); F.start('hacphong', 1730); F.weapon('wukong', 'staff', foe='hacphong'); F.weapon('hacphong', 'spear', foe='wukong')
    F.brawl('hacphong', ['wukong'], _t(TL, 'l10'), _t(TL, 'l13'), skills=[('lightning', {})], counter=False)
    return F

def ep16_s4(TL):          # R001 bi he thong dieu khien tan cong Ngo Khong
    F = fightfx.Fight(cast_R=dict(wukong=125, r001=118), by=('minh', 'bajie', 'satang', 'bachlong', 'honghai'))
    F.start('wukong', 1000); F.start('r001', 1400); F.weapon('wukong', 'staff', foe='r001')
    F.brawl('wukong', ['r001'], _t(TL, 'l7'), _t(TL, 'l19'), skills=[('quake', {}), ('whirl', {}), ('giant_staff', {})])
    return F

# ---------------------------------------------------------------- ep03/ep04 (danh nhau dung doan)
def ep03_s6(TL):          # lang lua thuc: Ngo Khong dap 3 tieu yeu (dau canh) + Bat Gioi dap trum (cuoi canh)
    F = fightfx.Fight(cast_R=dict(wukong=125, bajie=125), by=('minh',)); F.ARENA = (700, 1460)
    for w, x in (('wukong', 900), ('bajie', 300), ('imp1', 1700), ('imp2', 1790), ('imp3', 1900), ('impboss', 1500)): F.start(w, x)
    F.weapon('wukong', 'staff', foe='imp1'); F.weapon('bajie', 'rake', foe='impboss')
    c0, c1 = TL.SCHED['clash'][0], TL.SCHED['clash'][1]
    F.brawl('wukong', ['imp1', 'imp2', 'imp3'], c0, c1, skills=[('clones', {}), ('giant_staff', {})])
    s0, s1 = TL.SCHED['smash'][0], TL.SCHED['smash'][1]; F.ARENA = (1020, 1560)   # Ngo Khong dang bi bua troi o x=760: Bat Gioi danh o ben phai
    F.brawl('bajie', ['impboss'], s0, s1, skills=[('whirl', {}), ('quake', {})])
    return F

def ep04_s3(TL):          # Sa Tang dung bao truong chan 3 thuy quai o bo song
    F = fightfx.Fight(cast_R=dict(satang=125), by=('minh', 'wukong', 'bajie')); F.ARENA = (640, 1320)
    for w, x in (('satang', 1280), ('wimp', 1700), ('wimp2', 1800), ('wimp3', 1900)): F.start(w, x)
    F.weapon('satang', 'shovel', foe='wimp')
    F.brawl('satang', ['wimp', 'wimp2', 'wimp3'], _t(TL, 'l6'), _t(TL, 'l11')-.2, skills=[('quake', {})])
    return F

def ep04_s6(TL):          # tran thuy quai: Bat Gioi, Sa Tang, roi Ngo Khong ha dau linh
    F = fightfx.Fight(cast_R=dict(wukong=125, bajie=125, satang=125), by=('minh',)); F.ARENA = (560, 1320)
    for w, x in (('wukong', 560), ('bajie', 790), ('satang', 1010), ('wboss', 1650), ('wimp', 1400), ('wimp2', 1500), ('wimp3', 1750)): F.start(w, x)
    F.weapon('wukong', 'staff', foe='wboss'); F.weapon('bajie', 'rake', foe='wimp'); F.weapon('satang', 'shovel', foe='wimp3')
    F.brawl('bajie', ['wimp', 'wimp2'], _t(TL, 'l8'), _t(TL, 'l11'), skills=[('whirl', {})])
    F.brawl('satang', ['wimp3'], _t(TL, 'l14'), _t(TL, 'l17'), skills=[('quake', {})])
    F.brawl('wukong', ['wboss', 'wimp'], _t(TL, 'l21'), TL.SCHED['smash'][1], skills=[('clones', {}), ('giant_staff', {})])
    return F
