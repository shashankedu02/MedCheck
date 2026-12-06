# Read result aloud (D-035)

A button on the result screen speaks the result in the browser. Frontend only: it changes no OCR, extraction, matching,
decision, dataset, threshold or expiry behaviour.

## What is spoken
`medcheck_ui/speech.py::spoken_text` builds the text from the same strings the screen shows, in the same order: the
headline, the explanation, the batch checked, "Checked against: <period> CDSCO NSQ list only.", for an alert the action
check, then every caveat including the full limitation text. When a photo alert is preserved after a manual entry, it is
spoken first, as on screen. Only the batch number differs from the screen: it is spelled character by character
("letter O, zero, letter I, one") so look-alike characters cannot be misheard. Nothing is added, shortened or softened.

The earlier plan said the spoken text must never contain "safe", "genuine" or "authentic". That is too crude: the required
limitation text itself says the result does not mean a medicine is safe or genuine. The tested rule is stricter in the way
that matters: every spoken sentence must also be on screen, and a clean negative is never spoken as "is safe".

## On-device voices only
Some browsers' default voices send the text to an online service, which would break the no-network rule (D-034 hosted mode
included). The script (`medcheck_ui/assets/speech.js`) uses a voice only when the browser reports `localService === true`
(preferring English India, then any English). If there is none, or the browser has no speech API, the button is disabled
with a plain note. It uses no `fetch`, XHR, WebSocket or storage (tested).

## Privacy boundary
The stage component still receives only a phase and a status name. This second component receives the spoken text, which
contains the batch number the user is already looking at. The text goes to JavaScript running in the same page and is not
sent anywhere by MedCheck.

## Existing tests adjusted
`tests/test_ui_scene.py::_components` used to return every browser component and several tests assert exactly one, carrying
only a phase and a status. It now selects the stage component by name (`medcheck_stage`), so those privacy assertions apply
unchanged to the stage. The speech component is a second, separately named component. This was needed because CI failed on
the first push (17930ed) with the extra component present; the exact failing assertion could not be read from the public
logs, so the fix is inferred from the tests that count components and is confirmed only by the next CI run.

## Tests and what they do not cover
`tests/test_ui_speech.py` (14 tests): spelling, order, every spoken sentence present on screen, no action check for a
no-alert, no batch line when no batch was read, preserved photo alert first, no network or storage calls in the script, and
(with Node installed) the button's behaviour with fake voices: online-only voice disables it, a local voice is used, a voice
that does not declare itself local is not used. A mutation check (removing the `localService` condition) fails two tests.

**Not tested: a real browser.** It was not possible to run Streamlit or a browser here, so the following are unverified:
that the component mounts in Streamlit 1.67 and shows the button where intended; that the browser's `localService` value is
truthful on each OS; voice quality for Hindi or Kannada (English only). Before relying on it, check on the demonstration
laptop: the button appears after a result, speaks with the network disconnected, and the browser's network tab shows no
request. Record browser, OS and voice there.
