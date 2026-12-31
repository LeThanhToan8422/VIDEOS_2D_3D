"""Kiểm một tập đã dựng theo khổ hình của series: python engine/kiem_video.py <series> <epNN>"""
import json, pathlib, re, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent


def kiem(video, fmt):
    loi = []
    info = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', str(video)], capture_output=True, text=True, check=True).stdout)
    v = next(s for s in info['streams'] if s['codec_type'] == 'video'); dai = float(info['format']['duration'])
    if fmt.get('size') and [v['width'], v['height']] != fmt['size']: loi.append(f"khổ hình {v['width']}x{v['height']}, cần {fmt['size']}")
    if fmt.get('seconds') and not fmt['seconds'][0] <= dai <= fmt['seconds'][1]: loi.append(f"dài {dai:.0f}s, cần {fmt['seconds']}")
    if not any(s['codec_type'] == 'audio' for s in info['streams']): return loi+['không có tiếng']
    log = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', str(video), '-vn', '-af', 'silencedetect=n=-40dB:d=0.8,volumedetect', '-f', 'null', '-'], capture_output=True, text=True, errors='replace').stderr
    lang = re.findall(r'silence_start: ([\d.]+)', log)
    if lang: loi.append(f'{len(lang)} khoảng lặng quá 0,8s, đầu tiên ở giây {lang[0]}')
    dinh = re.search(r'max_volume: (-?[\d.]+) dB', log)
    if dinh and float(dinh[1]) > -.3: loi.append(f'đỉnh {dinh[1]} dB, dễ vỡ tiếng')
    return loi


if __name__ == '__main__':
    series, ep = sys.argv[1:3]
    fmt = json.loads((ROOT/'series'/series/'series.json').read_text('utf-8')).get('format', {})
    loi = kiem(ROOT/'series'/series/'output'/f'{ep}_FULL.mp4', fmt)
    print('\n'.join(loi) or 'ĐẠT'); sys.exit(1 if loi else 0)
