"""Tighten TTS audio: trim lead/trail silence, shorten internal pauses (keeping all speech), optional speed-up (pitch kept). Needs ffmpeg for tempo."""
import subprocess, wave, pathlib, numpy as np
def _read(p):
    w = wave.open(str(p)); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32)/32768; return a, w.getframerate()
def _write(p, a, sr):
    w = wave.open(str(p), 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(a, -1, 1)*32767).astype(np.int16).tobytes()); w.close()
def tighten(src, dst, tempo=1.08, thr_db=-48, keep_pause=.09, pad=.04):
    a, sr = _read(src); h = int(sr*.01); n = len(a)//h; db = 20*np.log10(np.sqrt((a[:n*h].reshape(n, h)**2).mean(1))+1e-9); voiced = db > thr_db
    idx = np.where(voiced)[0]
    if len(idx) == 0: _write(dst, a, sr); return
    s, e = max(0, idx[0]-int(pad*100)), min(n, idx[-1]+1+int(pad*100)); out = []; i = s
    while i < e:
        if voiced[i]:
            j = i
            while j < e and voiced[j]: j += 1
            out.append(a[i*h:j*h]); i = j
        else:
            j = i
            while j < e and not voiced[j]: j += 1
            gap = (j-i)*.01; keep = min(gap, max(keep_pause, .0)) if gap > .15 else gap     # long pauses shortened, short ones untouched
            seg = a[i*h:(i+int(round(keep*100)))*h]; out.append(seg*np.linspace(1, 1, len(seg))); i = j
    y = np.concatenate(out); fi = int(sr*.004); y[:fi] *= np.linspace(0, 1, fi); y[-fi:] *= np.linspace(1, 0, fi)
    tmp = pathlib.Path(str(dst)+'.tmp.wav'); _write(tmp, y, sr)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(tmp), '-af', f'atempo={tempo}', str(dst)], check=True); tmp.unlink()
def dur(p):
    w = wave.open(str(p)); return w.getnframes()/w.getframerate()
def tighten_dir(raw_dir, out_dir, rename=lambda n: n, tempo=1.08):
    raw_dir, out_dir = pathlib.Path(raw_dir), pathlib.Path(out_dir); out_dir.mkdir(parents=True, exist_ok=True); d = {}
    for p in sorted(raw_dir.glob('*.wav')):
        out = out_dir/rename(p.name); tighten(p, out, tempo); d[rename(p.name)[:-4]] = dur(out)
    return d
