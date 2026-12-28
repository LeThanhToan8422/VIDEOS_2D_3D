"""VieNeu (local) voices for one episode.
  1) venv:   C:\\Users\\as\\tdk01\\.venv\\Scripts\\python.exe tts.py ep01
  2) normal: python tts.py ep01 --tighten      (trim silences, tempo 1.08, write dur.json)"""
import sys, pathlib, json
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import wi

ep = sys.argv[1]
_, scenes = wi.parse(ep)
if '--tighten' in sys.argv:
    sys.path.insert(0, str(wi.SERIES.parents[1]/'engine'))
    import voicefx
    total = 0
    for i, sc in enumerate(scenes):
        A = wi.scene_dir(ep, i)/'audio'
        d = {}
        for x in sc['seq']:
            if x[0] != 'line': continue
            out = A/f'{x[1]}.wav'
            voicefx.tighten(A/'raw'/f'{x[1]}.wav', out, 1.08); d[x[1]] = voicefx.dur(out)
        json.dump(d, open(A/'dur.json', 'w')); total += sum(d.values())
    print('speech seconds', round(total, 1))
else:
    from vieneu import Vieneu
    t = Vieneu(); done = 0
    for i, sc in enumerate(scenes):
        raw = wi.scene_dir(ep, i)/'audio'/'raw'
        for x in sc['seq']:
            if x[0] != 'line': continue
            _, lid, who, kind, text = x
            voice, say = wi.VOICE[who], wi.say_text(text)
            f, tag = raw/f'{lid}.wav', raw/f'{lid}.txt'
            key = f'{voice}|{say}'
            if f.exists() and tag.exists() and tag.read_text(encoding='utf-8') == key: continue
            if not say.strip('. …'): say = 'Ừm.'
            a = t.infer(text=say, voice=voice); t.save(a, str(f)); tag.write_text(key, encoding='utf-8'); done += 1
            print(i, lid, round(len(a)/24000, 2), flush=True)
    print('new', done)
