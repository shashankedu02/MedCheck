# Capture guidance (D-036)

After a photo is chosen and before "Check this photo" is pressed, MedCheck can say why the photo may be hard to read. It is
advice only: it never blocks the check, never changes a status, and is not used by OCR, extraction, matching or the decision
(a test checks the engine modules do not import it). The photo is measured in memory and the numbers are discarded.

| Code | Fires when (all in `medcheck/config.py`, UNCALIBRATED) | Advice |
|---|---|---|
| `low_resolution` | shorter side < 800 px | move closer / higher camera setting |
| `blurred` | variance of the Laplacian < 60 (photo shrunk to a long side of 800 px first) | hold steady, refocus |
| `glare` | more than 3% of pixels at brightness 250 or more | tilt away from light |
| `dark` | mean brightness < 70 | better light |

A general line is always shown with any advice: photograph the face of the pack that carries the batch line, uncut by the frame.

## Evidence and limits
- Thresholds were chosen on **synthetic** images (text drawn on a plain background, blurred, darkened, given a blown-out
  patch). They have **not** been measured on real pack photos. The false-warning rate on good photos and the hit rate on
  known-unreadable photos (T001, T019, T020, T025 in the earlier development set) are therefore **unknown**. The photos are
  not in the repository, so this could not be done here. The plan's exit gate for that measurement is still open.
- Foil and embossing add texture, so a blurred photo of a foil strip can still score above the blur threshold. A missing warning
  is not a promise of a readable photo.
- Not detected: wrong face of the pack, batch cut by the frame, text orientation, curved surfaces. (Pack-region and
  batch-line-visible checks from the plan are not built.)
- The advice box was not seen in a running Streamlit app here; the guard code swallows any error so a failure only hides the
  advice.

## Tests
`tests/test_capture_quality.py` (15): each check fires on its synthetic case and a clean image stays quiet, blur verdict does
not depend on resolution, a small glare speck does not fire, determinism and ordering, thresholds live in config, wording has
none of the banned words, the module imports only cv2/numpy/PIL and does no I/O, engine modules do not use it.
