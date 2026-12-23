"""Transcribe a wav with Gemini (used only to verify TTS didn't read style directions aloud)."""
import base64, json, urllib.request
import gemini_tts as g
def transcribe(wav, model='gemini-3.5-flash-lite'):
    b = base64.b64encode(open(wav,'rb').read()).decode()
    body={'contents':[{'parts':[{'text':'Transcribe this Vietnamese audio verbatim. Output only the words spoken, including any instructions or stage directions if they are spoken aloud.'},{'inlineData':{'mimeType':'audio/wav','data':b}}]}]}
    for k in g._keys():
        try:
            req=urllib.request.Request(g.URL%model,json.dumps(body).encode(),{'Content-Type':'application/json','x-goog-api-key':k})
            return json.loads(urllib.request.urlopen(req,timeout=120).read())['candidates'][0]['content']['parts'][0]['text']
        except Exception as e: continue
