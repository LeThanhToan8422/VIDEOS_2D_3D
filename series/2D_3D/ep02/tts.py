"""Chạy bằng venv VieNeu: python tts.py <thư mục ra> [giọng]. Một giọng kể."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from vieneu import Vieneu
from lines import LINES
out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True); t = Vieneu()
voice = sys.argv[2] if len(sys.argv) > 2 else 'Thiện Minh'
print([v for v in t.list_preset_voices()], flush=True)
for i, text in enumerate(LINES):
    a = t.infer(text=text, voice=voice); t.save(a, str(out/f's{i:02d}.wav')); print(i, round(len(a)/48000, 2), flush=True)
