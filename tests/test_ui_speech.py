"""Read result aloud (medcheck_ui/speech.py, assets/speech.js).

The spoken text must be the displayed text: same headline, explanation, dataset period, action check and caveats, in the same
order, with only the batch number spelled out. These tests need no browser. What they do NOT cover: a real browser's voices
(see docs/READ_ALOUD.md)."""
from __future__ import annotations

import re
import shutil
import subprocess
from dataclasses import replace
from html import unescape
from pathlib import Path

import pytest

from medcheck.decision import LIMITATION_TEXT, system_error_decision
from medcheck.image_input import ImageRejected
from medcheck.models import Decision, Status, SystemFailure
from medcheck.pipeline import ScanResult
from medcheck_ui import result as view
from medcheck_ui import speech

ROOT = Path(__file__).resolve().parent.parent
PERIOD = "AUG-2026"


def text_of(html: str) -> str:
    html = re.sub(r"<style>.*?</style>", " ", html, flags=re.S)
    return unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html))).strip()


def decision(status, headline, explanation, batch="HLAS50019", action="", caveats=(LIMITATION_TEXT,)):
    return Decision(status, "t", headline, explanation, caveats, batch_as_read=batch, action_check=action)


ALERT = ScanResult(decision=decision(Status.ALERT_FOUND, "Alert found", "This batch is on the list.", "TG261185", "Compare the printed batch with the pack."))
NO_ALERT = ScanResult(decision=decision(Status.NO_ALERT_FOUND, "No alert found", "No listed batch matched."))
UNABLE = ScanResult(decision=decision(Status.UNABLE_TO_VERIFY, "Unable to verify", "The batch could not be read reliably.", batch=None))
SYSTEM = ScanResult(decision=system_error_decision(SystemFailure.DATASET_INTEGRITY))
REJECTED = ScanResult(rejection=ImageRejected("too_small", "The image is too small."))
ALL = [ALERT, NO_ALERT, UNABLE, SYSTEM, REJECTED]


def test_spell_separates_lookalikes():
    assert speech.spell("O0") == "letter O, zero"
    assert speech.spell("I1") == "letter I, one"
    assert speech.spell("S5B8") == "letter S, five, letter B, eight"
    assert speech.spell("ab-12/3.") == "letter a, letter b, dash, one, two, slash, three, dot"
    assert speech.spell("") == ""


@pytest.mark.parametrize("result", ALL)
def test_every_spoken_sentence_is_on_screen(result):
    screen = text_of(view.top_html(result, PERIOD) + view.bottom_html(result))
    d = result.decision
    pieces = [result.rejection.message] if result.rejection else [d.headline]
    if d is not None and not result.rejection:
        pieces += [d.explanation, f"Checked against: {PERIOD} CDSCO NSQ list only."] if not d.is_system_error else [d.explanation]
        pieces += list(d.caveats)
    spoken = speech.spoken_text(result, PERIOD)
    for piece in pieces:
        assert piece.strip() in screen, piece
        assert piece.strip() in spoken, piece


def test_alert_speaks_batch_period_action_and_limitation_in_order():
    spoken = speech.spoken_text(ALERT, PERIOD)
    order = ["Alert found", "This batch is on the list.", "Batch checked: letter T, letter G, two, six, one, one, eight, five.", f"Checked against: {PERIOD} CDSCO NSQ list only.", "Check before acting. Compare the printed batch with the pack.", LIMITATION_TEXT]
    positions = [spoken.index(p) for p in order]
    assert positions == sorted(positions)


def test_clean_negative_is_never_spoken_as_safe():
    spoken = speech.spoken_text(NO_ALERT, PERIOD)
    assert "No alert found" in spoken and LIMITATION_TEXT in spoken
    assert not re.search(r"\b(is|are) (safe|genuine|authentic)\b", spoken, re.I)


def test_action_check_only_for_alerts_and_nothing_for_a_missing_batch():
    assert "Check before acting" not in speech.spoken_text(NO_ALERT, PERIOD)
    assert "Batch checked" not in speech.spoken_text(UNABLE, PERIOD)


def test_system_error_does_not_claim_a_dataset_check():
    assert "Checked against" not in speech.spoken_text(SYSTEM, PERIOD)


def test_empty_result_is_silent():
    assert speech.spoken_text(ScanResult(), PERIOD) == ""


def test_preserved_photo_alert_is_spoken_before_the_manual_result():
    from medcheck.models import BatchSource, ManualEntry

    manual = ManualEntry(raw="XY12", key="XY12", source=BatchSource.USER_ENTERED, confirmed=True)
    result = ScanResult(decision=NO_ALERT.decision, manual=manual, photo_result=ALERT)
    assert result.preserved_photo_alert is ALERT
    spoken = speech.spoken_text(result, PERIOD)
    assert spoken.startswith("Alert found for the batch read from the photo.")
    assert spoken.index("Batch read from the photo: letter T") < spoken.index("No alert found")
    assert "You then entered a different batch" in spoken


def test_no_network_or_storage_in_the_script():
    js = "\n".join(line for line in speech.script().splitlines() if not line.strip().startswith("//"))
    assert not re.search(r"\b(fetch|XMLHttpRequest|WebSocket|sendBeacon|localStorage|sessionStorage|indexedDB)\b", js)
    assert "localService === true" in js


NODE = shutil.which("node")
HARNESS = r"""
import {pathToFileURL} from 'node:url';
const mod = await import(pathToFileURL(process.argv[2]).href);
const run = (voices, speechOn=true) => {
  const els = {}; const mk = (id) => els[id] || (els[id] = {id, style:{}, children:[], disabled:false, textContent:'', querySelector(sel){return mk(sel.slice(1));}, set innerHTML(v){}, appendChild(){}, parentNode:null});
  globalThis.document = {getElementById: (id) => els[id] || null, createElement: () => mk('mc-speak'), body: {appendChild(){}}};
  const spoken = [];
  const synth = {getVoices: () => voices, cancel(){}, speak(u){spoken.push(u);}, addEventListener(){}, removeEventListener(){}};
  globalThis.window = speechOn ? {speechSynthesis: synth} : {};
  globalThis.SpeechSynthesisUtterance = speechOn ? function(t){this.text=t;} : undefined;
  mod.default({data:{text:'hello'}});
  const btn = els['mc-speak'].querySelector('#mc-speak-btn'); const note = els['mc-speak'].querySelector('#mc-speak-note');
  return {btn, note, spoken};
};
const out = {};
let r = run([{name:'net', lang:'en-US', localService:false}]); out.onlineOnly = {disabled:r.btn.disabled, note:r.note.textContent};
r = run([{name:'net', lang:'en-US', localService:false}, {name:'loc', lang:'en-IN', localService:true}]); out.hasLocal = {disabled:r.btn.disabled}; r.btn.onclick(); out.spokeWith = r.spoken[0] && {text:r.spoken[0].text, voice:r.spoken[0].voice.name};
r = run([], false); out.noApi = {disabled:r.btn.disabled, note:r.note.textContent};
r = run([{name:'x', lang:'en-US'}]); out.unknownLocal = {disabled:r.btn.disabled};
console.log(JSON.stringify(out));
"""


@pytest.mark.skipif(NODE is None, reason="node not installed")
def test_button_uses_only_on_device_voices(tmp_path):
    import json

    (tmp_path / "harness.mjs").write_text(HARNESS, encoding="utf-8")
    (tmp_path / "speech.mjs").write_text(speech.script(), encoding="utf-8")
    done = subprocess.run([NODE, str(tmp_path / "harness.mjs"), str(tmp_path / "speech.mjs")], capture_output=True, text=True, timeout=30)
    assert done.returncode == 0, done.stderr
    out = json.loads(done.stdout)
    assert out["onlineOnly"]["disabled"] is True and "online voice service" in out["onlineOnly"]["note"]
    assert out["hasLocal"]["disabled"] is False
    assert out["spokeWith"] == {"text": "hello", "voice": "loc"}
    assert out["noApi"]["disabled"] is True and "not available" in out["noApi"]["note"]
    assert out["unknownLocal"]["disabled"] is True, "a voice that does not say it is local must not be used"
