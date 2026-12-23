"""Gemini TTS with API-key rotation + disk cache.

Keys: secrets/gemini_keys.txt (one per line, gitignored). Never print keys.
Exhausted keys (daily quota) are remembered in secrets/gemini_state.json (per UTC-ish day).
"""
import base64, hashlib, json, pathlib, time, wave, urllib.request, urllib.error, datetime
import paths

ROOT = paths.ROOT
KEYFILE = ROOT / 'secrets' / 'gemini_keys.txt'
STATE = ROOT / 'secrets' / 'gemini_state.json'
MODEL = 'gemini-2.5-flash-preview-tts'
URL = 'https://generativelanguage.googleapis.com/v1beta/models/%s:generateContent'
SR = 24000


def _keys():
    return [k.strip() for k in KEYFILE.read_text().splitlines() if k.strip() and not k.startswith('#')]


def _today():
    return datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=-8))).strftime('%Y-%m-%d')  # quota resets ~midnight Pacific


def _state():
    try:
        s = json.loads(STATE.read_text())
    except Exception:
        s = {}
    if s.get('day') != _today():
        s = {'day': _today(), 'dead': []}
    return s


def _save(s):
    STATE.write_text(json.dumps(s))


class QuotaExhausted(Exception):
    pass


def _call(key, text, voice, model):
    body = {'contents': [{'parts': [{'text': text}]}],
            'generationConfig': {'responseModalities': ['AUDIO'],
                                 'speechConfig': {'voiceConfig': {'prebuiltVoiceConfig': {'voiceName': voice}}}}}
    req = urllib.request.Request(URL % model, json.dumps(body).encode(),
                                 {'Content-Type': 'application/json', 'x-goog-api-key': key})
    with urllib.request.urlopen(req, timeout=120) as r:
        d = json.loads(r.read())
    part = d['candidates'][0]['content']['parts'][0]['inlineData']
    return base64.b64decode(part['data'])


def synth(text, voice, out_wav, model=MODEL, log=print):
    """Synthesize `text` (may include style direction) -> wav at out_wav. Cached by content hash."""
    out = pathlib.Path(out_wav)
    cache = paths.work('gemini_cache') if hasattr(paths, 'work') else pathlib.Path(paths.WORK)
    h = hashlib.sha1(f'{model}|{voice}|{text}'.encode()).hexdigest()[:20]
    cf = pathlib.Path(cache) / f'{h}.wav'
    if cf.exists():
        b = cf.read_bytes(); out.write_bytes(b); return (len(b) - 44) // 2
    keys = _keys(); s = _state()
    tries = 0; rot = 0
    while True:
        alive = [i for i in range(len(keys)) if i not in s['dead']]
        if not alive:
            raise QuotaExhausted('all keys exhausted today')
        i = alive[rot % len(alive)]
        try:
            pcm = _call(keys[i], text, voice, model)
            if len(pcm) < 2000:
                raise ValueError('empty audio')
        except urllib.error.HTTPError as e:
            msg = e.read().decode('utf8', 'ignore')
            if e.code == 429:
                if 'PerDay' in msg or 'per day' in msg.lower() or 'RequestsPerDay' in msg:
                    s['dead'].append(i); _save(s); log(f'  key#{i+1} daily quota gone -> next'); continue
                rot += 1; tries += 1
                log(f'  key#{i+1} rate-limited -> next key'); time.sleep(4 if tries % len(alive) == 0 else 0.5)
                if tries > 60: raise QuotaExhausted('rate limited too long')
                continue
            if e.code in (400, 401, 403):
                log(f'  key#{i+1} HTTP {e.code} -> dead'); s['dead'].append(i); _save(s); continue
            log(f'  HTTP {e.code}; retry'); time.sleep(3); tries += 1
            if tries > 10: raise
            continue
        except (ValueError, KeyError, IndexError, urllib.error.URLError, TimeoutError) as e:
            tries += 1; log(f'  retry ({type(e).__name__})'); time.sleep(2)
            if tries > 10: raise
            continue
        break
    with wave.open(str(cf), 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm)
    out.write_bytes(cf.read_bytes())
    return len(pcm) // 2
