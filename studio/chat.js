// Khung chat với Sếp. Chữ từ máy chủ luôn gán bằng textContent (không chèn HTML).
(() => {
  const TOKEN = document.currentScript.dataset.token;
  const css = document.createElement('style');
  css.textContent = `#bossBtn{position:fixed;right:16px;bottom:16px;z-index:60;padding:12px 18px;border:0;border-radius:24px;background:#f2a33c;color:#1d1a2b;font:600 15px system-ui;cursor:pointer;box-shadow:0 4px 14px #0008}
#bossBox{position:fixed;right:16px;bottom:72px;z-index:60;width:min(420px,calc(100vw - 32px));height:min(560px,calc(100vh - 100px));display:none;flex-direction:column;background:#1d1a2bf2;color:#eee;border:1px solid #ffffff22;border-radius:14px;font:14px/1.45 system-ui;box-shadow:0 8px 30px #000a}
#bossBox header{display:flex;justify-content:space-between;align-items:center;padding:10px 14px;border-bottom:1px solid #ffffff22;font-weight:600}
#bossBox header button{background:none;border:0;color:#aaa;cursor:pointer;font:13px system-ui}
#bossLog{flex:1;overflow-y:auto;padding:12px;display:flex;flex-direction:column;gap:8px}
#bossLog div{white-space:pre-wrap;overflow-wrap:anywhere;padding:8px 11px;border-radius:10px;max-width:92%}
#bossLog .ban{align-self:flex-end;background:#3b5bdb}#bossLog .sep{background:#ffffff14}#bossLog .viec{background:#0006;font:12px ui-monospace,monospace;color:#9fd3a8;flex:none;padding:5px 9px}#bossLog .viec summary{cursor:pointer}#bossLog .viec pre{margin:6px 0 0;max-height:180px;overflow:auto;white-space:pre-wrap;font:inherit}#bossLog .loi{background:#7a2230}
#bossLog details.bb{background:#ffffff10;border-radius:10px;padding:6px 10px;flex:none}#bossLog details.bb pre{white-space:pre-wrap;font:12px/1.45 system-ui;margin:6px 0 0}
#bossForm{display:flex;gap:8px;padding:10px;border-top:1px solid #ffffff22}
#bossInput{flex:1;resize:none;height:54px;border-radius:8px;border:1px solid #ffffff33;background:#0005;color:#eee;padding:8px;font:14px system-ui}
#bossSend{border:0;border-radius:8px;background:#f2a33c;color:#1d1a2b;font-weight:600;padding:0 16px;cursor:pointer}#bossSend:disabled{opacity:.5;cursor:wait}`;
  const el = (tag, props, ...kids) => { const n = Object.assign(document.createElement(tag), props); n.append(...kids); return n; };
  const log = el('div', {id: 'bossLog'}), input = el('textarea', {id: 'bossInput', placeholder: 'Nhắn cho Sếp… (Enter để gửi)', maxLength: 4000});
  const send = el('button', {id: 'bossSend', textContent: 'Gửi'}), clear = el('button', {type: 'button', textContent: 'Cuộc mới'});
  const minutes = el('button', {type: 'button', textContent: 'Biên bản họp'});
  let reading = false;                                  // đang xem biên bản thì không vẽ đè
  const box = el('div', {id: 'bossBox'}, el('header', {}, 'Sếp Claude', el('span', {}, minutes, clear)), log, el('form', {id: 'bossForm'}, input, send));
  const btn = el('button', {id: 'bossBtn', textContent: '💬 Nhắn Sếp'});
  document.head.append(css); document.body.append(box, btn);
  for (const type of ['keydown', 'keyup', 'wheel', 'pointerdown']) box.addEventListener(type, e => e.stopPropagation());   // không để cảnh 3D bắt phím, chuột
  let shown = '', timer;
  const call = async body => {
    const r = await fetch('/chat', {method: body ? 'POST' : 'GET', headers: {'X-Chill-Token': TOKEN, ...(body && {'Content-Type': 'application/json'})}, body: body && JSON.stringify(body)});
    if (!r.ok) throw new Error(r.status === 403 ? 'trang đã cũ, hãy tải lại' : 'máy chủ lỗi ' + r.status);
    return r.json();
  };
  const paint = data => {
    send.disabled = data.busy;
    if (reading) return;
    const key = JSON.stringify(data);
    if (key === shown) return; shown = key;
    const open = new Set([...log.querySelectorAll('details[open]')].map(d => d.dataset.i));
    log.replaceChildren(...data.messages.map((m, i) => {
      if (m.who !== 'viec') return el('div', {className: m.who, textContent: m.text, title: m.at});
      const cut = m.text.indexOf(':');                     // kết quả lệnh gấp lại, bấm mới xem
      const d = el('details', {open: open.has(String(i))}, el('summary', {textContent: 'Lệnh: ' + m.text.slice(0, cut)}), el('pre', {textContent: m.text.slice(cut + 1).trim()}));
      d.dataset.i = i;
      return el('div', {className: 'viec', title: m.at}, d);
    }));
    if (data.busy) log.append(el('div', {className: 'sep', textContent: 'Sếp đang xem…'}));
    log.scrollTop = log.scrollHeight;
  };
  const fail = e => { shown = ''; log.append(el('div', {className: 'loi', textContent: 'Không gửi được: ' + e.message})); send.disabled = false; };
  const refresh = () => call().then(paint).catch(() => {});
  btn.onclick = () => {
    const open = box.style.display !== 'flex'; box.style.display = open ? 'flex' : 'none'; clearInterval(timer);
    if (open) { shown = ''; refresh(); timer = setInterval(refresh, 2000); input.focus(); }
  };
  const submit = async () => {
    const text = input.value.trim(); if (!text || send.disabled) return;
    send.disabled = true;
    try { const data = await call({text}); if (data.error) fail(new Error(data.error)); else { input.value = ''; paint(data); } } catch (e) { fail(e); }
  };
  send.onclick = e => { e.preventDefault(); submit(); };
  input.onkeydown = e => { if (e.key === 'Enter' && !e.shiftKey && !e.isComposing) { e.preventDefault(); submit(); } };
  clear.onclick = () => call({reset: true}).then(paint).catch(fail);
  const showMinutes = async () => {
    const r = await fetch('/meetings', {headers: {'X-Chill-Token': TOKEN}});
    if (!r.ok) throw new Error('không mở được biên bản');
    const d = await r.json();
    log.replaceChildren(el('div', {className: 'sep', textContent: 'VIỆC CÁC CUỘC HỌP GIAO\n' + d.report.join('\n')}),
      ...d.minutes.map(m => el('details', {className: 'bb'}, el('summary', {textContent: 'Họp ' + m.name}), el('pre', {textContent: m.text}))));
    log.scrollTop = 0;
  };
  minutes.onclick = () => {
    reading = !reading; minutes.textContent = reading ? 'Về khung chat' : 'Biên bản họp'; shown = '';
    (reading ? showMinutes() : refresh()).catch(fail);
  };
  if (location.hash === '#hop') { btn.onclick(); minutes.onclick(); }
  if (location.hash === '#chat') btn.onclick();
})();
