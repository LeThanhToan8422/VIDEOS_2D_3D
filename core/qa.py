"""Hard gate kỹ thuật (đặc tả §12.1): lỗi là chặn đăng, điểm cao cũng không qua. Đo bằng ffprobe/ffmpeg, không dùng AI.
Một báo cáo cho một tập, gồm mọi file của tập đó kèm checksum, nên biết báo cáo ứng với đúng bản video nào."""
import json, re, subprocess
from core import config, db, importer, policy, privacy

REVIEWER = 'qa.technical'


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=3600,
                          creationflags=getattr(subprocess, 'BELOW_NORMAL_PRIORITY_CLASS', 0))


def measure(path):
    """số đo thô của một file"""
    p = run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', str(path)])
    if p.returncode: return {'broken': p.stderr.strip()[:300] or 'ffprobe lỗi'}
    info = json.loads(p.stdout); v = next((s for s in info['streams'] if s['codec_type'] == 'video'), None); a = next((s for s in info['streams'] if s['codec_type'] == 'audio'), None)
    m = {'duration': float(info['format'].get('duration', 0)), 'video': v and {'codec': v['codec_name'], 'width': v['width'], 'height': v['height'], 'fps': v['r_frame_rate']},
         'audio': a and {'codec': a['codec_name']}}
    if not v or not a: return m
    # giải mã trọn file một lượt: khung đen, đứng hình, im lặng, độ lớn
    r = run(['ffmpeg', '-hide_banner', '-nostats', '-threads', '4', '-i', str(path), '-vf', 'blackdetect=d=1:pix_th=0.05,freezedetect=n=-60dB:d=6',
             '-af', 'silencedetect=n=-45dB:d=3,volumedetect', '-f', 'null', '-'])
    log = r.stderr
    if r.returncode: return {**m, 'broken': log.strip()[-300:]}
    m['errors'] = [l.strip()[:200] for l in log.splitlines() if re.search(r'Invalid data|error while decoding|corrupt|Invalid NAL', l)][:5]
    m['black'] = [[float(s), float(e)] for s, e in re.findall(r'black_start:([\d.]+) black_end:([\d.]+)', log)]
    nums = lambda key: [float(x) for x in re.findall(rf'{key}: (-?[\d.]+)', log)]
    start = nums('silence_start'); end = nums('silence_end')
    m['silence'] = [[s, end[i] if i < len(end) else m['duration']] for i, s in enumerate(start)]
    fs = nums('freeze_start'); fd = nums('freeze_duration')
    m['freeze'] = [[s, fd[i] if i < len(fd) else m['duration'] - s] for i, s in enumerate(fs)]
    for key in ('mean_volume', 'max_volume'): m[key] = (nums(key) or [None])[0]
    return m


def judge(m, kind, limits):
    """(lỗi chặn đăng, cảnh báo)"""
    bad, warn = [], []
    if m.get('broken'): return [f'file hỏng: {m["broken"]}'], warn
    v, a = m.get('video'), m.get('audio')
    if not v: return ['không có hình'], warn
    if not a: return ['không có tiếng'], warn
    w, h = limits[kind]['size']
    if (v['width'], v['height']) != (w, h): bad.append(f'khung {v["width"]}x{v["height"]}, cần {w}x{h}')
    if v['codec'] != 'h264' or a['codec'] != 'aac': bad.append(f'codec {v["codec"]}/{a["codec"]}, cần h264/aac')
    if v['fps'] != limits['fps']: bad.append(f'fps {v["fps"]}, cần {limits["fps"]}')
    lo, hi = limits[kind]['seconds']
    if not lo <= m['duration'] <= hi: bad.append(f'dài {m["duration"]:.0f}s, ngoài {lo}-{hi}s')
    bad += [f'lỗi giải mã: {e}' for e in m['errors']]
    inside = lambda s, e: s > 1 and e < m['duration'] - 1                      # mờ từ/đến đen ở đầu cuối là bình thường
    bad += [f'đen hình {e-s:.1f}s ở {s:.0f}s' for s, e in m['black'] if e - s >= limits['black_seconds'] and inside(s, e)]
    dark = sum(e - s for s, e in m['black'])
    if dark >= .5*m['duration']: bad.append(f'đen hình {dark:.0f}s trên {m["duration"]:.0f}s')       # đen từ giây 0 không phải "mờ từ đen"
    for s, e in m['silence']:
        if e - s >= limits['silence_block']: bad.append(f'im lặng {e-s:.1f}s ở {s:.0f}s')
        elif e - s >= limits['silence_warn'] and inside(s, e): warn.append(f'im lặng {e-s:.1f}s ở {s:.0f}s')
    if m['mean_volume'] is None or m['mean_volume'] < limits['min_mean_db']: bad.append(f'tiếng quá nhỏ ({m["mean_volume"]} dB)')
    if m['max_volume'] is not None and m['max_volume'] >= 0: warn.append('tiếng chạm đỉnh 0 dB, có thể vỡ')
    warn += [f'đứng hình {d:.0f}s ở {s:.0f}s' for s, d in m['freeze'] if d >= limits['freeze_warn']]
    return bad, warn


SIZES, RATES = ([1080, 1920], [1920, 1080]), ('24/1', '30/1', '60/1')


def for_series(limits, root, sid):
    """khung, fps, độ dài của video full theo "format" trong series.json; khai sai thì giữ mức chung. Các ngưỡng tiếng, đen, im lặng không đổi được ở đây"""
    try: f = json.loads((root/'series'/sid/'series.json').read_text('utf-8'))['format']
    except (OSError, ValueError, KeyError): return limits
    if not isinstance(f, dict): return limits
    out = dict(limits); long = dict(limits['long']); sec = f.get('seconds')
    if f.get('size') in SIZES: long['size'] = f['size']
    if f.get('fps') in RATES: out['fps'] = f['fps']
    if isinstance(sec, list) and len(sec) == 2 and all(isinstance(x, (int, float)) for x in sec) and 10 <= sec[0] < sec[1] <= 1200: long['seconds'] = sec
    out['long'] = long
    return out


def episode(con, episode_id, root=importer.ROOT, measure=measure, log=print):
    """kiểm mọi file còn trên máy của một tập, ghi qa_reports; trả về (đạt?, findings) hoặc None nếu không có file"""
    rows = con.execute('SELECT storage_uri, type FROM assets WHERE episode_id=? AND local=1 ORDER BY type, part', (episode_id,)).fetchall()
    if not rows: return None
    limits = for_series(config.get(con, 'qa.limits'), root, episode_id.split(':')[0]); files = {}
    for r in rows:
        f = root/r['storage_uri']
        if f.exists():
            m = measure(f); bad, warn = judge(m, 'short' if r['type'] == 'short' else 'long', limits); files[r['storage_uri']] = {'sha256': importer.sha256(f), 'fail': bad, 'warn': warn}
        else: files[r['storage_uri']] = {'sha256': None, 'fail': ['không còn file'], 'warn': []}
        log(('!! ' if files[r['storage_uri']]['fail'] else 'OK ') + r['storage_uri'] + ''.join(f'\n     chặn: {x}' for x in files[r['storage_uri']]['fail'])
            + ''.join(f'\n     chú ý: {x}' for x in files[r['storage_uri']]['warn']), flush=True)
    sid, ep = episode_id.split(':')
    for note in privacy.episode(root, sid, int(ep[2:])):
        for x in files.values(): x['fail'].append(note)
    if (root/'.git').exists() and (root/'series'/'giay_phep.json').exists():       # tài sản không rõ quyền dùng: chặn, điểm cao cũng không bù
        loose = [f for f in policy.unlicensed(root) if f.startswith((f'series/{sid}/', 'engine/', 'assets/'))]
        for x in files.values():
            if loose: x['fail'].append(f'tài sản chưa khai nguồn: {", ".join(loose[:3])}')
    passed = not any(x['fail'] for x in files.values())
    version = run(['ffmpeg', '-version']).stdout.split('\n')[0][:80]
    with db.tx(con):
        con.execute('INSERT INTO qa_reports VALUES(?,?,?,?,?,?,?,?)', (db.new_id(), episode_id, int(passed), None, db.dumps({'files': files, 'limits': limits}), REVIEWER, version, db.now()))
        db.audit(con, REVIEWER, 'qa.report', episode_id, after={'passed': passed})
    return passed, files
