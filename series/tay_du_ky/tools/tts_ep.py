"""VieNeu TTS cho cả tập + rút gọn khoảng lặng (tempo 1.08) + dur.json.  Chạy bằng venv TTS:
  C:\\Users\\as\\tdk01\\.venv\\Scripts\\python.exe tts_ep.py ep02 [scene..]   (cần PHONEMIZER_ESPEAK_LIBRARY, PYTHONIOENCODING=utf8)
Bước tighten chạy bằng python thường: python tts_ep.py ep02 --tighten"""
import sys, pathlib, json
ROOT = pathlib.Path(__file__).resolve().parents[3]; ep = sys.argv[1]
scs = [a for a in sys.argv[2:] if not a.startswith('--')] or ['scene%02d' % i for i in range(1, 9)]
if '--tighten' in sys.argv:
    sys.path.insert(0, str(ROOT/'engine')); import paths, voicefx
    for sc in scs:
        D = paths.SERIES_DIR/'episodes'/ep/sc/'audio'
        d = voicefx.tighten_dir(str(D/'raw'), str(D), tempo=1.08); json.dump(d, open(D/'dur.json', 'w')); print(sc, 'tightened', len(d), round(sum(d.values()), 1))
else:
    from vieneu import Vieneu
    t = Vieneu()
    for sc in scs:
        D = ROOT/'series/tay_du_ky/episodes'/ep/sc; sys.path.insert(0, str(D))
        import importlib; L = importlib.import_module('lines'); raw = D/'audio'/'raw'; raw.mkdir(parents=True, exist_ok=True)
        for lid, who, sub, say, p in L.LINES:
            f = raw/f'{lid}.wav'
            if f.exists(): continue
            a = t.infer(text=say or sub.lstrip('.'), voice=L.VOICE[who]); t.save(a, str(f)); print(sc, lid, round(len(a)/24000, 2), flush=True)
        sys.path.pop(0); del sys.modules['lines']
