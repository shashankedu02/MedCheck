// "Read result aloud": a button that speaks the text it is given, using an ON-DEVICE voice only.
// Some browsers' default voices send the text to an online service; that would break MedCheck's no-network rule, so a voice is
// used only if the browser reports localService === true, and the button is disabled otherwise.
// The browser's report cannot be verified from here (see docs/READ_ALOUD.md). No fetch, XHR or storage is used.
const ID = 'mc-speak';

function pickLocalVoice(voices) {
  const local = (voices || []).filter((v) => v && v.localService === true);
  const lang = (v) => String(v.lang || '').toLowerCase().replace('_', '-');
  return local.find((v) => lang(v) === 'en-in') || local.find((v) => lang(v).startsWith('en')) || null;
}

export default function (component) {
  const text = String((component.data && component.data.text) || '');
  const synth = window.speechSynthesis;
  let root = document.getElementById(ID);
  if (!root) {
    root = document.createElement('div');
    root.id = ID;
    root.style.cssText = 'position:fixed;right:16px;bottom:16px;z-index:50;max-width:320px;font:14px system-ui,sans-serif;color:#e6f0ff;background:#06142b;border:1px solid #7dd3fc;border-radius:10px;padding:10px 12px';
    root.innerHTML = '<button type="button" id="mc-speak-btn" style="font:inherit;padding:6px 10px;border-radius:8px;border:1px solid #7dd3fc;background:#0b2a55;color:#e6f0ff;cursor:pointer"></button><p id="mc-speak-note" role="status" style="margin:6px 0 0;font-size:12px"></p>';
    document.body.appendChild(root);
  }
  const btn = root.querySelector('#mc-speak-btn');
  const note = root.querySelector('#mc-speak-note');
  let speaking = false;
  let voice = null;

  function refresh() {
    if (!synth || typeof SpeechSynthesisUtterance === 'undefined') {
      voice = null; btn.disabled = true; btn.textContent = 'Read result aloud';
      note.textContent = 'Reading aloud is not available in this browser.'; return;
    }
    voice = pickLocalVoice(synth.getVoices());
    btn.disabled = !voice || !text;
    btn.textContent = speaking ? 'Stop reading' : 'Read result aloud';
    note.textContent = voice ? '' : 'No on-device voice was found, so reading aloud is off. This keeps the text from being sent to an online voice service.';
  }
  function stop() { if (synth) synth.cancel(); speaking = false; refresh(); }
  btn.onclick = () => {
    if (speaking) { stop(); return; }
    if (!voice || !text) return;
    synth.cancel();
    const u = new SpeechSynthesisUtterance(text);
    u.voice = voice; u.lang = voice.lang; u.rate = 0.95;
    u.onend = u.onerror = () => { speaking = false; refresh(); };
    speaking = true; refresh(); synth.speak(u);
  };
  if (synth && synth.addEventListener) synth.addEventListener('voiceschanged', refresh);
  refresh();
  return () => { if (synth) { synth.cancel(); if (synth.removeEventListener) synth.removeEventListener('voiceschanged', refresh); } if (root && root.parentNode) root.parentNode.removeChild(root); };
}
