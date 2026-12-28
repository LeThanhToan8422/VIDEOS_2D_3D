"""Nhường máy: hệ thống không giành CPU/RAM với việc khác của bạn. Chạy bên trong render_queue (chủ của các tiến trình render).
- Render luôn chạy ưu tiên thấp.
- Chương trình ngoài dùng nhiều CPU, hoặc RAM sắp cạn -> TẠM DỪNG render (không mất khung), trả RAM; máy rảnh thì chạy tiếp.
- RAM cạn: dừng trước rồi đo lại. Trả xong mà hết thiếu thì do mình: tự giảm số tiến trình, không báo. Vẫn thiếu thì do bên ngoài: báo Sếp.
Tắt tính năng: tạo file guard.off trong thư mục tdk_work.
  python -X utf8 series/tay_du_ky/tools/guard.py        # xem số đo hiện tại
"""
import atexit, collections, ctypes, json, os, pathlib, sys, threading, time
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths, psutil

W = paths.WORK.parent; STATE = W/'may.json'; POOL = W/'pool.txt'
CPU_BUSY, CPU_FREE = 45, 25          # % CPU do chương trình NGOÀI dùng
RAM_LOW, RAM_OK = 1.5, 3.0           # GB trống
STEP = 10                            # giây giữa hai lần đo
CHAY, NHUONG = 'chay', 'nhuong'


def low_priority(p=None):
    try: (p or psutil.Process()).nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
    except (psutil.Error, AttributeError): pass


class Guard:
    def __init__(self, root=None):
        self.root = root or psutil.Process(); self.seen = {}; self.state = CHAY; self.paused = []
        self.busy = 0; self.calm = 0; self.why = ''; self.external = False; self.ram_quiet_until = 0

    def tree(self):
        try: return self.root.children(recursive=True)
        except psutil.Error: return []

    def measure(self):
        """(CPU% do bên ngoài, RAM trống GB, RAM mình đang giữ GB)"""
        total = psutil.cpu_percent(); mine = 0.0; ram = 0
        for p in [psutil.Process()] + self.tree():
            p = self.seen.setdefault((p.pid, p.create_time() if p.is_running() else 0), p)     # cpu_percent cần cùng một đối tượng giữa hai lần
            try: mine += p.cpu_percent(); ram += p.memory_info().rss
            except psutil.Error: pass
        return max(0.0, total - mine/psutil.cpu_count()), psutil.virtual_memory().available/2**30, ram/2**30

    def others(self, n=3):
        mine = {os.getpid()} | {p.pid for p in self.tree()}; use = collections.Counter()
        for p in psutil.process_iter(['name', 'memory_info']):
            if p.pid not in mine and p.info['memory_info'] and p.info['name'] != 'MemCompression': use[p.info['name']] += p.info['memory_info'].rss
        return ', '.join(f'{k} {v/2**30:.1f} GB' for k, v in use.most_common(n))

    def save(self):
        try: STATE.write_text(json.dumps(dict(state=self.state, why=self.why, external=self.external, time=time.time()), ensure_ascii=False), 'utf-8')
        except OSError: pass

    def pause(self):
        self.paused = self.tree()
        for p in self.paused:
            try:
                p.suspend()
                h = ctypes.windll.kernel32.OpenProcess(0x0500, False, p.pid)            # trả RAM thật về cho máy
                if h: ctypes.windll.psapi.EmptyWorkingSet(h); ctypes.windll.kernel32.CloseHandle(h)
            except (psutil.Error, AttributeError): pass
        self.state = NHUONG

    def resume(self):
        for p in self.paused:
            try: p.resume()
            except psutil.Error: pass
        self.paused = []; self.state = CHAY

    def fewer(self):
        """lần sau render ít tiến trình hơn (engine/play.py đọc file này)"""
        now = max(2, len(self.tree()) - 2)
        POOL.write_text(str(min(6, now)))

    def tick(self, now=None):
        now = now or time.time(); cpu, free, ram = self.measure(); log = None
        low = free < RAM_LOW and now >= self.ram_quiet_until
        if self.state == CHAY:
            self.busy = self.busy + 1 if cpu >= CPU_BUSY else 0
            if self.tree() and low:
                self.pause(); time.sleep(3); after = psutil.virtual_memory().available/2**30
                if after >= RAM_OK:                                   # do mình: trả lại là đủ
                    self.fewer(); self.resume(); self.ram_quiet_until = now + 900
                    log = 'RAM cạn do chính việc render: lần sau dùng ít tiến trình hơn.'
                else:
                    self.external = True; self.why = f'Máy thiếu RAM do chương trình ngoài văn phòng ({self.others()}). Render đang tạm dừng.'; log = self.why
            elif self.tree() and self.busy >= 3:
                self.external = False; self.why = f'Bạn đang dùng máy (chương trình khác chiếm {cpu:.0f}% CPU): render tạm dừng nhường chỗ.'; self.pause(); log = self.why
        else:
            self.calm = self.calm + 1 if cpu < CPU_FREE and free >= RAM_OK else 0
            if self.calm >= 6:                                        # rảnh liền 1 phút mới chạy lại
                self.resume(); self.calm = self.busy = 0; self.external = False; self.why = ''; log = 'Máy đã rảnh: render chạy tiếp.'
        self.save(); return log

    def run(self, off=W/'guard.off'):
        while True:
            try:
                if off.exists():
                    if self.state == NHUONG: self.resume()
                else:
                    msg = self.tick()
                    if msg: print(time.strftime('%H:%M:%S'), msg, flush=True)
            except Exception as e:  # noqa
                self.resume(); print('guard loi:', e, flush=True)
            time.sleep(STEP)


def start():
    """gọi trong render_queue: hạ ưu tiên (tiến trình con thừa hưởng) và canh máy"""
    low_priority(); g = Guard(); atexit.register(g.resume)
    threading.Thread(target=g.run, daemon=True).start(); return g


if __name__ == '__main__':
    g = Guard(); g.measure(); time.sleep(2); c, f, r = g.measure()
    print(f'CPU ngoai {c:.0f}% | RAM trong {f:.1f} GB | dung nhieu: {g.others(5)}')
