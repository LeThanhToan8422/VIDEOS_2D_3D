"""12-second 1920x1080 24fps animation stress-test for all 6 Full Hybrid What If characters:
0-3s: Expressions, blinking, lip-sync visemes & head tilt
3-6s: Body poses & gestures (point, cross, cheer_w, headhold, shrug, sit)
6-9s: Walking left->right & flipping right->left
9-12s: Running & high jumping with squash-and-stretch
Usage: python series/what_if/tools/test_motion.py"""
import os, sys, math, pathlib, subprocess
os.environ['TDK_SERIES'] = 'what_if'
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3] / 'engine'))
import paths
import cairo
from chibi import *
from characters import main as peter, crush, bestie, gamer, rival, side

W, H_, FPS, DUR = 1920, 1080, 24, 12.0
N_FRAMES = int(FPS * DUR)
OUT_DIR = paths.OUTPUT
OUT_DIR.mkdir(parents=True, exist_ok=True)
OUT_MP4 = OUT_DIR / 'test_motion.mp4'
SNAP_DIR = OUT_DIR / 'sheets'
SNAP_DIR.mkdir(parents=True, exist_ok=True)

CAST6 = [('PETER', peter), ('CRUSH', crush), ('BESTIE', bestie), ('GAMER', gamer), ('RIVAL', rival), ('SIDE', side)]

def draw_bg(cr):
    g = cairo.LinearGradient(0, 0, 0, 780)
    g.add_color_stop_rgb(0, *H('#CFC0D6')); g.add_color_stop_rgb(1, *H('#F0DFD8'))
    cr.rectangle(0, 0, W, 780); cr.set_source(g); cr.fill()
    cr.rectangle(0, 780, W, 300); cr.set_source_rgb(*H('#B08360')); cr.fill()
    for i in range(1, 6):
        limb(cr, (0, 780 + i * i * 9), (W, 780 + i * i * 9), 3, H('#946A4C'))
    rrect(cr, 110, 130, 380, 340, 14); fs(cr, H('#FFF5DC'), 12)
    limb(cr, (300, 130), (300, 470), 10, H('#946A4C')); limb(cr, (110, 300), (490, 300), 10, H('#946A4C'))
    rrect(cr, 1380, 560, 460, 230, 55); fs(cr, H('#9382AB'), 6)
    rrect(cr, 1350, 690, 520, 130, 40); fs(cr, H('#A695BE'), 6)

def draw_banner(cr, title):
    rrect(cr, W / 2 - 440, 28, 880, 64, 32)
    cr.set_source_rgba(.12, .09, .16, .82); cr.fill()
    cr.select_font_face('Segoe UI', 0, 1); cr.set_font_size(30); cr.set_source_rgb(1, 1, 1)
    cr.move_to(W / 2 - cr.text_extents(title).width / 2, 70); cr.show_text(title)

def draw_char(cr, fn, name, x, y, R, e, ground_y=940):
    # ground shadow scales down as character jumps higher
    h_air = max(0.0, ground_y - y)
    sh_k = max(0.45, 1.0 - h_air / 320.0)
    ell(cr, x, ground_y + R * .02, R * .88 * sh_k, R * .12 * sh_k)
    cr.set_source_rgba(.14, .08, .12, .22 * sh_k); cr.fill()
    fn(cr, x, y, R, dict(e), 'down')
    cr.select_font_face('Segoe UI', 0, 1); cr.set_font_size(22); cr.set_source_rgb(*INK)
    cr.move_to(x - cr.text_extents(name).width / 2, ground_y + 38); cr.show_text(name)

def render_frame(fi):
    t = fi / FPS
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H_)
    cr = cairo.Context(s)
    draw_bg(cr)

    xs_base = [195 + i * 305 for i in range(6)]
    ground_y = 940
    R = 108

    if t < 3.0:
        # Phase 1: Expressions, blink, lip-sync visemes, head nod
        draw_banner(cr, '1. BIEU CAM, CHOP MAT, NHEP MIENG & NGHIENG DAU')
        exprs = ['neutral', 'happy', 'smug', 'shock', 'rage', 'worried']
        visemes = ['vM', 'vA', 'vO', 'vE', 'vU', 'vA']
        phase_i = int(t * 2.0) % len(exprs)
        vis_i = int(t * 8.0) % len(visemes)
        blink = (fi % 36) in (18, 19)
        for idx, (name, fn) in enumerate(CAST6):
            ex_k = exprs[(phase_i + idx) % len(exprs)]
            e = dict(EXPR[ex_k])
            if t > 1.5:
                e['mouth'] = visemes[(vis_i + idx) % len(visemes)]
            if blink and e.get('eyes') == 'open':
                e['eyes'] = 'closed'
            e['ht'] = math.sin(t * 5.0 + idx * .9) * .11
            e['sy'] = 1.0 + math.sin(t * 4.0 + idx) * .018
            draw_char(cr, fn, name, xs_base[idx], ground_y, R, e, ground_y)

    elif t < 6.0:
        # Phase 2: Body poses & gestures with smooth blending
        draw_banner(cr, '2. TU THE CO THE (POINT / CROSS / CHEER / HEADHOLD / SHRUG / SIT)')
        plist = ['point', 'cross', 'cheer_w', 'headhold', 'shrug', 'sit']
        u_tot = (t - 3.0) * 2.0
        p0 = int(u_tot) % len(plist)
        p1 = (p0 + 1) % len(plist)
        frac = min(1.0, (u_tot - int(u_tot)) * 2.2)
        for idx, (name, fn) in enumerate(CAST6):
            a = plist[(p0 + idx) % len(plist)]
            b = plist[(p1 + idx) % len(plist)]
            e = dict(EXPR['happy' if b == 'cheer_w' else 'smug' if name == 'PETER' else 'neutral'])
            e['pose_mix'] = (a, b, frac)
            e['ht'] = math.sin(t * 4.5 + idx) * .08
            draw_char(cr, fn, name, xs_base[idx], ground_y, R, e, ground_y)

    elif t < 9.0:
        # Phase 3: Walking right then flipping left
        draw_banner(cr, '3. DI BO & QUAY DAU (WALK CYCLE + FLIP TRAI/PHAI)')
        lt = t - 6.0
        going_right = lt < 1.5
        prog = (lt / 1.5) if going_right else (1.0 - (lt - 1.5) / 1.5)
        shift_x = (prog - 0.5) * 280.0
        cyc = (lt * 4.2) % 2.0
        a, b, u = ('walk_a', 'walk_b', cyc) if cyc < 1.0 else ('walk_b', 'walk_a', cyc - 1.0)
        for idx, (name, fn) in enumerate(CAST6):
            bob = abs(math.sin(lt * 4.2 * math.pi + idx * .4)) * 16.0
            e = dict(EXPR['smug' if name == 'PETER' else 'neutral'])
            e['pose_mix'] = (a, b, u)
            e['sx'] = 1.0 if going_right else -1.0
            e['ht'] = math.sin(lt * 8.4 + idx) * .06
            draw_char(cr, fn, name, xs_base[idx] + shift_x, ground_y - bob, R, e, ground_y)

    else:
        # Phase 4: Running + High Jump with squash & stretch
        draw_banner(cr, '4. CHAY & NHAY CAO (RUN CYCLE + JUMP SQUASH & STRETCH)')
        lt = t - 9.0
        if lt < 1.5:
            # Fast run right->left
            prog = lt / 1.5
            shift_x = (0.5 - prog) * 340.0
            cyc = (lt * 6.5) % 2.0
            a, b, u = ('run_a', 'run_b', cyc) if cyc < 1.0 else ('run_b', 'run_a', cyc - 1.0)
            for idx, (name, fn) in enumerate(CAST6):
                bob = abs(math.sin(lt * 6.5 * math.pi + idx * .5)) * 28.0
                e = dict(EXPR['happy' if idx % 2 else 'smug'])
                e['pose_mix'] = (a, b, u)
                e['sx'] = -1.0
                e['ht'] = -0.08 + math.sin(lt * 13.0 + idx) * .07
                draw_char(cr, fn, name, xs_base[idx] + shift_x, ground_y - bob, R, e, ground_y)
        else:
            # High jump with anticipation squash -> airborne stretch -> landing squash
            jt = (lt - 1.5) / 1.5  # 0..1
            for idx, (name, fn) in enumerate(CAST6):
                # slight staggered jump timing
                j = (jt * 1.15 - idx * 0.03)
                j = max(0.0, min(1.0, j))
                if j < 0.18:
                    # crouch squash
                    k = j / 0.18
                    jump_h, sx, sy, pose = 0.0, 1.0 + .10 * k, 1.0 - .12 * k, 'sit'
                elif j < 0.80:
                    # airborne parabola + stretch + cheer_w!
                    u = (j - 0.18) / 0.62
                    jump_h = math.sin(u * math.pi) * 210.0
                    stretch = 0.08 * math.cos(u * math.pi)
                    sx, sy, pose = 1.0 - abs(stretch) * .6, 1.0 + abs(stretch), 'cheer_w'
                else:
                    # landing squash & recovery
                    u = (j - 0.80) / 0.20
                    k = math.sin(u * math.pi)
                    jump_h, sx, sy, pose = 0.0, 1.0 + .11 * k, 1.0 - .13 * k, 'stand'
                e = dict(EXPR['happy'], pose=pose, sx=sx, sy=sy, ht=math.sin(j * math.pi * 2) * .12)
                draw_char(cr, fn, name, xs_base[idx], ground_y - jump_h, R, e, ground_y)

    # Save 4 keyframe snapshots for visual inspection
    if fi == 48:  s.write_to_png(str(SNAP_DIR / 'motion_01_expr.png'))
    if fi == 108: s.write_to_png(str(SNAP_DIR / 'motion_02_poses.png'))
    if fi == 186: s.write_to_png(str(SNAP_DIR / 'motion_03_walk.png'))
    if fi == 262: s.write_to_png(str(SNAP_DIR / 'motion_04_jump.png'))
    return s.get_data()

cmd = [
    'ffmpeg', '-y', '-loglevel', 'error',
    '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H_}', '-r', str(FPS), '-i', '-',
    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-preset', 'fast',
    str(OUT_MP4)
]
proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
for fi in range(N_FRAMES):
    proc.stdin.write(render_frame(fi))
proc.stdin.close()
rc = proc.wait()
assert rc == 0, f'ffmpeg failed with {rc}'
print(f'Rendered {OUT_MP4} ({N_FRAMES} frames, {DUR}s @ {FPS}fps)')
