"""Generate Gemini-TTS audio for a scene: gen_voices.py <ep> <scene> [tempo]
Writes raw wavs to scene/audio/raw (24k), tightened to scene/audio, dur.json. Cached, key-rotating."""
import sys, pathlib, json, ast, re, shutil
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths, gemini_tts, voicefx
import voices
ep, sc = sys.argv[1], sys.argv[2]; tempo = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
D = paths.SERIES_DIR/'episodes'/ep/sc; sys.path.insert(0, str(D)); import lines as L
src = (D/'build.py').read_text(encoding='utf8')
KIND = ast.literal_eval(re.search(r'^KIND = (\{.*?\})\n', src, re.S | re.M).group(1))
prefix = 's2_' if sc == 'scene02' else ''
raw = D/'audio'/'raw'; out = D/'audio'; raw.mkdir(parents=True, exist_ok=True)
for f in raw.glob('*.wav'): f.unlink()
for lid, who, sub, say, p in L.LINES:
    text = say or sub.lstrip('.'); kind = KIND[lid][0]
    n = gemini_tts.synth(voices.prompt(who, kind, text), voices.CAST[who]['voice'], str(raw/f'{prefix}{lid}.wav'))
    print(lid, who, kind, round(n/24000, 2), flush=True)
dur = voicefx.tighten_dir(str(raw), str(out), tempo=tempo)
json.dump({k[len(prefix):] if prefix and k.startswith(prefix) else k: v for k, v in (dur or {}).items()}, open(out/'dur.json', 'w'))
