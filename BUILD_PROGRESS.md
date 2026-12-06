# MedCheck Build Progress

Single source of truth for resuming development. Update at the end of every milestone/session.
Run tests with: `.venv\Scripts\python.exe -m pytest -q`

## Current state
**Deployment preparation (2026-11-15, branch `ui-redesign`, D-034, NOT deployed)**: for Streamlit Community Cloud. `requirements.txt` now carries every pin including the OCR stack (`opencv-python==5.0.0.93` replaces the headless wheel, because `rapidocr-onnxruntime` declares `opencv-python` and a single file cannot use `--no-deps`); new `packages.txt` (`tesseract-ocr`, `libgl1`, `libglib2.0-0`); new `medcheck_ui/hosting.py` switches the privacy wording to the hosted truth (photo uploaded to the server, processed in memory, not saved or logged by MedCheck, no external OCR) when hosted; `docs/DEPLOYMENT.md` is the runbook. Verified locally: full suite (`pytest -q` -> **475 passed** in 92 s: 461 baseline + 14 in `tests/test_hosting.py`), resolver dry-run for Linux CPython 3.13 with the full transitive set. **Not verified:** any Linux install, Tesseract/libGL on Linux, GitHub repository (none exists yet; no remote configured; `gh` not installed), collaborator access, the cloud build, the live app, and whether `server.address = "localhost"` is acceptable to the platform. Owner choices recorded: private repository `shashankedu02/MedCheck`, deploy branch `ui-redesign`, Python 3.13 in Advanced settings. No OCR, extraction, matching, decision, dataset, threshold or expiry change. PROJECT_GUIDE.md's "bound to localhost / no network calls" describe local runs only; not edited, flagged for the owner.

**Competition finalisation (2026-11-15, branch `ui-redesign`, D-033)**: audit items AU-1 and AU-5 implemented and tested; held-out history corrected. **AU-1:** a manual batch entry can no longer erase an OCR `Alert found`: the original photo result is kept (`ScanResult.photo_result`, also after repeated entries), the photo's alert, action check and matched record stay visible in the redesigned and the basic renderer, and the user's result is shown separately with a statement that it does not cancel or disprove the photo's alert (`tests/test_photo_alert_preserved.py`, 16 tests). **AU-5:** story scene 3 and the scanning overlay describe the real agreement rule (wording only; `tests/test_ui_scene_story.py`). **Held-out correction:** the seven reserved photos were OCR'd in the first baseline run `run_20261114_200938` and later visually read by an AI model, so they were never untouched; all 27 photos still have Pending ground truth and no reference is physical-pack verified; the seven are not independent held-out samples (corrected in `OCR_INVESTIGATION`, `V2_REVIEW`, `HELDOUT_EVALUATION`, `POSTER_FACTS` and the `heldout_ids.txt` comment header; the ID list and every run record are unchanged). Not done: AU-2, AU-3, AU-4, AU-6..AU-10 and OA items (post-BTS); no browser verification of this change was performed by me (AppTest and headless HTML only); the owner's normal-browser look is not recorded. No extraction, matching, decision, dataset, threshold, expiry or dependency change.

**Documentation baseline after M16**: `docs/ARCHITECTURE.md` was rewritten from the committed code (baseline `f24770f`, branch `ui-redesign`): layers, module-by-module status (implemented + tested / manually verified / unverified), runtime flow, safety invariants with their enforcing code and tests, failure taxonomy, privacy boundary, test map, architectural evolution with reasons, known limitations and thirteen open issues recorded for the independent audit (OA-1 to OA-13; none reproduced or fixed by the baseline). Two clarifications were then recorded: **D-014** stays OPEN, pending further evaluation planning, with the original 60-image proposal and the evidence-category revision shown side by side and both marked unapproved and unexecuted (`docs/EVALUATION.md`, `docs/DECISIONS.md`); and the **look-alike fold** is documented as it is implemented (O->0, I->1, L->1, S->5, B->8: it can only add abstention and never produces a match, an alert or a clean negative; the L extension of D-005's four pairs is recorded as OA-11 to OA-13, matching code unchanged). `docs/DECISIONS.md` rows put in numeric order with a superseded-decisions table; `PROJECT_SPEC`, `TECH_STACK`, `WORKFLOWS`, `DEPLOYMENT`, `DEBUGGING_GUIDELINES`, `TESTING_GUIDELINES`, `SECURITY_GUIDELINES`, `README` and the `PROJECT_GUIDE.md` document map reconciled. No application code, test, dataset or dependency changed. **Next phase: an independent architecture and test-coverage audit of this implementation** (line/branch coverage has never been measured; no coverage tool is installed).

**M16 (result-screen redesign and clickable batch readings, branch `ui-redesign`, NOT merged to master)**: D-031 and D-032. `medcheck_ui/result.py` (new), `app.py`, tests `test_ui_result.py` and `test_batch_suggestions.py` (new), updates to `test_app.py`, `test_alert_check.py`, `test_decision.py`. Frontend only apart from one approved engine wording line (`medcheck/decision.py`: after a user-corrected or typed batch, `No alert found` says "the batch you entered", not "read from the photo"). No OCR, extraction, matching, classification, dataset, threshold or expiry change (`git diff` on `medcheck/` is that single line).
- **Validation done by me:** full suite `pytest -q` -> **443 passed** (99 s). The four result states, the manual correction workflow (tick required, edit clears tick, corrected value labelled and shown apart from the OCR value, invalid input, markup escaping) and the clickable readings (exact string, no preselection, click never confirms or submits) were driven through Streamlit's `AppTest` against the real `app.py`, with real uploads of the demo images where an image gives the state; new tests were checked to fail when the behaviour is deliberately broken (D1 wording; suggestion callback not clearing the tick; callback upper-casing the reading). Layout of the alert and unable screens was seen in a headless-Edge render of the result HTML (not the running app).
- **Validation done by the owner in a normal browser (owner-reported, not re-run by me):** the result-screen visual direction in the running app, the No alert found screen, and a sanity check of the clickable readings.
- **Not verified:** the physical BTS laptop rehearsal (pending, merge gate); no automated browser test exists (Playwright/Selenium are not installed), so CSS and layout are only checked by the owner's eyes.
- **Known limitation (accepted):** in the basic fallback rendering (only if `medcheck_ui.result` fails to import) the readings are shown twice (caption and buttons).
- **Docs:** D-031 (cited in `docs/UI_UX_GUIDELINES.md` without a decision entry) and D-032 added to `docs/DECISIONS.md`; guidelines and changelog updated.
- **Next phase:** comprehensive architecture validation and test-coverage assessment. Do not merge `ui-redesign` into master before the BTS laptop rehearsal.

**M15 (cinematic five-scene story, branch `ui-redesign`, NOT merged to master)**: `medcheck_ui/assets/stages.js` + `scene.js`, `theme.py`, D-030. Verified in headless Edge with real wheel scrolling (clock monotonic forward and backward, fast jumps are speed-limited flights), real upload and check (scan phase, verdict), resize/portrait, WebGL disabled, reduced motion, lite tier, no external requests, no console errors, ~29 fps. Needs the owner's visual approval in a normal browser window before any merge. Fallback cut-off 18:00, 2026-11-16.

**M14b (visual refinement, same branch; superseded by M15's scenes)**: after the owner's review of M14 the visuals were substantially reworked (see `docs/CHANGELOG.md`): realistic strip materials and lighting, cinematic scroll path, editorial story, collapsed sidebar, composed hero, scan sequence tied to the real OCR phase. Frontend only; same architecture, fallbacks and plain UI. Verified in headless Edge: 3D at ~29 fps, phases follow the real check, WebGL-disabled fallback, reduced motion (still frames), no external requests, no console errors. Still needs the owner's look in a normal browser window before any merge.

**M14 (3D interface, branch `ui-redesign`, NOT merged to master)**: frontend only (D-029). `medcheck_ui/` (stage, theme, story), vendored Three.js 0.170.0 in `static/vendor/three/`, `app.py` layout. Verified in headless Edge: static serving from the plain config, 3D at ~29 fps, scan phase during the real check, resize/aspect, scroll dimming, WebGL-disabled fallback, reduced motion (still frames), plain-UI switch, no external requests, no console errors. Tests: 375 passed (359 + 16 in `tests/test_ui_scene.py`). Audit fixes: `enableStaticServing` now in `config.toml` (the trial only passed it on the command line); cleanup releases the scene (a newer mount is never disposed by an older instance's cleanup); canvas resize updates the camera aspect; theme contrast tested; the earlier report cited a wrong hash for the line-ending commit (the real commit is `847eb0a`). Still to do before merge: a visual check by the owner in a normal browser window on the demo laptop (checklist in `docs/UI_UX_GUIDELINES.md`). Fallback cut-off: 18:00, 2026-11-16.

**M13 (completion sprint for Bengaluru Tech Summit, 2026-11-15)** is done: alert-side check (D-027), confirmation-aware metrics (D-028), labelled synthetic fixtures with a separate fixture check (7 of 7), documentation reconciled, poster facts in `docs/POSTER_FACTS.md`. No matching rule, threshold, dataset or expiry setting changed.

**M12 (reserved-photo evaluation)** is done: see `docs/HELDOUT_EVALUATION.md`. The 7 reserved photographs are now spent. No code or threshold changed. D-014 (evaluation protocol) is still open.

**M11 (D-026 confirmation policy)** is done: no clean negative (`No alert found` / `Expired`) is shown for any batch string until the user has compared it with the pack and confirmed; `Alert found` is never delayed. Triggered by a loosely cropped T003 read as `HLA50019` by both engines (true `HLAS0019`).

**M10 (V2 manual-testing review)** is done: see `docs/V2_REVIEW.md` and D-025. No safety rule changed; held-out photographs not used in the review's experiments (see the held-out note in the current state).

**V2 (M9) is implemented**: RapidOCR primary engine with Tesseract as extra evidence/fallback, glue-aware parser, rotation/crop cascade, manual batch entry (D-022..D-024). Real-photograph accuracy is still **not** evaluated (diagnostic runs on 20 development photos; the 7 reserved photos were used once in M12 and are now spent).

All milestones M0-M16 are complete and committed; M14-M16 (the interface) are on branch `ui-redesign` only and `master` is at M13 until the demonstration-laptop rehearsal. The application starts, accepts uploads, runs local OCR, extracts fields, matches against the dataset, and handles all four outcomes plus system errors. **Real-photograph accuracy has not been evaluated** (D-014 open), and `Expired` is intentionally disabled (D-007 open). See "What remains".

## Milestones
| ID | Milestone | Status |
|---|---|---|
| M0 | Repo baseline, .gitignore/.gitattributes, venv, pinned deps | DONE |
| M1 | Reproducible dataset pipeline, manifest/hashes, fail-closed loader | DONE |
| M2 | Normalization, date parsing, decision engine (truth-table tests) | DONE |
| M3 | Product parsing and batch matching incl. serial 38/157 collision | DONE |
| M4 | Image validation, preprocessing, OCR adapter, field extraction | DONE |
| M5 | Pipeline + Streamlit UI + privacy/error handling | DONE |
| M6 | Evaluation tooling, docs reconciliation, review guide, final README | DONE |
| M7 | Real-photograph evaluation workflow (`real_eval.py`, `run_evaluation.py`) | DONE |
| M8 | OCR failure investigation (no production change) | DONE |
| M9 | V2: RapidOCR primary, glue-aware parser, rotation/crop cascade, manual batch entry | DONE |
| M10 | V2 manual-testing review (speed, date/glue fixes, look-alike explanations) | DONE |
| M11 | D-026: clean negatives need the user's confirmation | DONE |
| M12 | One-time reserved-photograph evaluation (photos now spent) | DONE |
| M13 | Alert-side check (D-027), confirmation-aware metrics (D-028), labelled fixtures | DONE (on `master`, `ad8c68f`) |
| M14 / M14b | Three.js interface and visual refinement (D-029) | DONE on `ui-redesign`, not merged |
| M15 | Five-scene cinematic story (D-030) | DONE on `ui-redesign`, not merged; owner's normal-browser approval and laptop rehearsal pending |
| M16 | Result-screen redesign and clickable batch readings (D-031, D-032) | DONE on `ui-redesign` (`f24770f`), not merged |

## Reports
**M0** - baseline commit `78cc8d6` (byte-identical data blobs; `.gitattributes` stops CRLF conversion that had corrupted the committed data bytes); legacy CSV backup in `data/archive/` (hash-verified); `.venv` + pinned `requirements.txt`.

**M1** - `medcheck/config.py`, `dataset.py`, `scripts/build_dataset.py`, `data/dataset_manifest.json`; canonical `data/cdsco_august_2026_nsq.csv` (sha256 `980efb50e79cca3590cf2de9510609cf282140bb193126a5451d756b1d581036`, 220 records) built from the pinned official extraction. The official extraction was independently re-checked first (220 rows, serials 1-220, 22 pages, ASCII, 12 line-break cells; matches the extraction log).

**M2** - `models.py`, `normalization.py`, `dates.py`, `decision.py`. `Expired` never emitted (D-007 OPEN). Tests found and fixed a parser gap ("Sept").

**M3** - `product.py`, `matching.py`, `docs/MATCHING.md`. Serials 38/157 collide in both directions. Tests found and fixed a gap (serial 145 `DEC-Plus`, a brand-only dataset name). Simulated (no OCR): full label text -> 218/220 rows confirm; product name only -> 204; 38/157 always abstain.

**M4** - `image_input.py`, `preprocessing.py`, `ocr.py`, `extraction.py`. Tesseract is called directly with the image on stdin (no temp files; pytesseract dropped). Known limit: 2-character batches (serials 24, 26) are never extracted.

**M5** - `pipeline.py`, `app.py`, `.streamlit/config.toml` (localhost only, no telemetry, 10 MB cap). Verified through real Tesseract and the real Streamlit widgets (upload, camera, button). A live server was launched: health 200, listening on 127.0.0.1 only. Bugs found by tests and fixed: server bound to all interfaces; a corrupt upload crashed the preview before the friendly rejection.

**M6** - `evaluation.py` + `scripts/evaluate.py` (abstentions stay in denominators, Wilson intervals), `scripts/make_demo_images.py` (+ test that every README demo row is true), `docs/EVALUATION.md`, `docs/REVIEW_PROCESS.md`; README, PROJECT_GUIDE.md, AGENTS.md, TECH_STACK, TESTING_GUIDELINES, WORKFLOWS, CHANGELOG rewritten; superseded docs moved to `docs/archive/` with `git mv`; stale MANIFEST.md removed (hashes obsolete; in git history); pandas removed from requirements; docs link test added.

**M7 (real-photograph evaluation workflow)** - `medcheck/real_eval.py`, `scripts/run_evaluation.py`, `scripts/set_ground_truth.py`, `tests/test_real_eval.py` (10 tests). Runs `evaluation/incoming_photos/` through the unchanged pipeline; per-run folders under `evaluation/results/runs/` (never overwritten), latest copies in `evaluation/results/`; ground truth separate (`evaluation/ground_truth.csv`, all Pending). Photos and results are git-ignored (private). Command: `.\.venv\Scripts\python.exe scripts\run_evaluation.py`.
- First real run (`run_20261114_200938`): 27 files, 27 produced a verification outcome, 0 failures, originals unchanged. **All 27 = Unable to verify** (25 no batch label found, 2 ambiguous batch). OCR text on these photos is mostly noise. No ground truth exists, so nothing is scored; no thresholds or rules were changed in response.

**M8 (OCR investigation, no production change)** - see `docs/OCR_INVESTIGATION.md`; scripts in `experiments/ocr_investigation/` (outputs git-ignored). Held-out T009/T012/T015/T018/T021/T024/T027 excluded from the investigation's experiments (correction: they had been OCR'd in the baseline run `run_20261114_200938`; see the held-out note in the current state). Finding: engine (Tesseract vs a detector-based engine such as RapidOCR) dominates; orientation and crop are secondary; preprocessing/scale/denoise did not matter. Needs owner decision D-022 (new dependency) before implementing.

**M9 (V2: RapidOCR, parser, cascade, manual entry)** - `medcheck/ocr_rapid.py`, `regions.py`, parser/guards in `extraction.py`, cascade + `verify_manual` in `pipeline.py`, `BatchSource` provenance in `models.py`/`decision.py`, manual-entry UI in `app.py`, `requirements-ocr.txt` (pinned, `--no-deps`), model SHA-256 pins in `config.py`, `docs/OCR_ENGINES.md`, tests `test_v2_*.py` (+ additions to `test_app.py`, `test_pipeline.py`, `test_real_eval.py`). Safeguards unchanged: strict agreement, near-neighbour abstention (edit distance 2), O/0 collision (38/157), product corroboration, expiry disabled.
- **Diagnostic comparison on the same 20 development photos** (baseline `run_20261114_200938` rescored as `run_20261114_224752`; V2 final `run_20261114_224212`; the two earlier V2 runs `..._222616` and `..._223449` were pre-guard and are kept as history):

| | Baseline (Tesseract) | V2 |
|---|---|---|
| Outcomes | 20 x Unable to verify | 15 x Unable to verify, 5 x No alert found |
| Batch state | 18 not found, 2 ambiguous | 5 read, 9 ambiguous, 6 not found |
| Exact vs the 7 certain references | 0 | 3 (T006, T013, T014) |
| Incorrect reads accepted (certain refs) | 0 | 0 |
| Ambiguous (abstained) on certain refs | 1 | 4 (T003, T010, T011, T026: conflicting or single-pass readings) |
| Dates read (expiry / mfg) | 0 / 0 | 7 / 7 (not scored; expiry disabled) |
| Seconds per photo (mean / median / max) | 6.7 / 6.8 / 9.4 | 14.0 / 13.7 / 23.2 |

- **Safety findings during the diagnostic runs (fixed, with tests):** `30 deg C. Protect` (sentence fragment after a stray label) was accepted as a batch in the second V2 run and produced `No alert found` (T023); parser now rejects characters never seen in a listed batch and letter runs longer than 5, and ignores lines touching the image/crop edge. T019 was wrongly suspected to be cut off (erratum in `docs/OCR_INVESTIGATION.md`); its `SIH1166A` looks complete.
- **Open items for the owner:** (1) T008 returns `25S3GTA4` from both views and gives `No alert found`, but an embossed dimple may hide a further character; check T008 on the pack. (2) The seven certain references were read by eye by an AI model and need confirming on the physical packs. (3) Remaining `No alert found` results on development photos: T006, T013, T014 (exact), T008 (unverified), T019 (plausible).
- **Not done (by instruction):** the 7 reserved photographs were not used in the V2 diagnostic comparison (correction: they had been OCR'd in the baseline run and were processed by V2 later, in M12); no 60-image evaluation.

**M10 (V2 manual-testing review)** - `docs/V2_REVIEW.md`, scripts in `experiments/v2_review/`. Findings: startup `ImportError` = stale running server (reproduced, not a defect; app now shows a restart message); strict agreement is the only policy that accepted zero wrong batches in replay; dropped-`F` (`MG.JUL.2025`) caused both the missing manufacturing date and the date glued into the batch; erratic times were the engine's default ONNX threading (10.9 s vs 0.5 s per pass, identical text). Changes: bounded ONNX threads, warm-up, Tesseract concurrent (interleaved A/B: 52.8 s -> 38.9 s over 8 photos, identical decisions in 72 runs), date/glue fixes, look-alike conflict explanation, confirmation cleared on edit. Tested and rejected: looser agreement, early-stop rotations, batch-line re-read.
- Dev run `run_20261115_004829` vs the previous V2 run on the same 20 photos: outcomes and batch results identical (5 No alert found, 3 exact, 0 wrong, 4 abstained on the certain references); dates read 7 -> 8 (manufacturing) and 7 -> 8 (expiry). That run was slower (mean 21 s, max 63 s) because of background load, not the changes (see the interleaved A/B).

**M11 (D-026: clean negatives need the user's confirmation)** - `decision.py` (gate and wording), `models.py` (`Decision.batch_confirmed`), `app.py` (label "agreed by the OCR passes - not yet checked against the pack", checkbox and caption explaining that confirmation checks the printed number only), `real_eval.py` (withheld negative scored Inconclusive, counted as awaiting confirmation), tests, docs (`PROJECT_SPEC`, `UI_UX_GUIDELINES`, `MATCHING`, `README`, `PROJECT_GUIDE`, `ARCHITECTURE`, `OCR_ENGINES`, `EVALUATION`, `TESTING_GUIDELINES`, `DECISIONS` D-026, `V2_REVIEW` addendum).
- **Reproduced** with the reporter's file (read-only): both RapidOCR views read `HLA50019` on every run; strict agreement accepted it; nearest listed batch is 4-5 edits away, so no match and `No alert found`. Root cause: the look-alike safeguards are relative to listed batches or to disagreement between readings; they cannot see two engines agreeing on the same wrong character, and automatic S/5 substitution is forbidden. My earlier review had overstated strict agreement's protection ("correctly conservative") and the UI said "read consistently"; both corrected.
- **After the fix, same file:** `Unable to verify [ocr_batch_unconfirmed]`; user cannot confirm -> stays Unable; correct to `HLAS0019` and confirm -> `No alert found` (user_corrected); ticking `HLA50019` without looking -> recorded as the user's confirmation (no software can prevent that).
- **Dev run `run_20261115_013421`** (same 20 photos; the reserved 7 not included): 20 x Unable to verify; the 5 clean negatives (T006, T008, T013, T014, T019) are withheld as `ocr_batch_unconfirmed`; batch results unchanged (3 exact, 0 incorrect, 4 abstained on the certain references). Alerts are unaffected (none occur in the dev set).
- Tests: the old xfail for the gap now passes as a normal test; 12 existing tests updated for the new policy; one vacuous UI assertion (matched the page disclaimer) made strict; new tests for every batch source, `Expired`, alerts never delayed, grid invariant, UI wording and evaluation scoring.

**M12 (reserved-photo evaluation, one-time)** - commit verified `c83ecf3` with a clean tree; 7 photos hashed (unchanged vs. before, after and the original baseline run); unchanged pipeline run from outside the repo (`scripts/run_heldout_evaluation.py` is byte-identical); references read by eye after the run and BEFORE its results were viewed (`evaluation/reference_batches_heldout.csv`); nothing tuned. Results: 7 x `Unable to verify` (2 awaiting confirmation, 5 batch abstentions: 3 conflicts, 2 single-pass); against 4 certain references 1 exact, 0 incorrect, 3 abstained; T009 shows a likely wrong truncated reading agreed by two passes (`UBO20` for `UB02051`) that D-026 withheld; dates: expiry 5/7 and manufacturing 3/7 read, none wrong; time mean 7.8 s (4.8-11.3). Not established: any accuracy, any alert detection (no listed pack), independence for T024 (same pack as T003) and T027 (same maker as T026). Owner's four browser tests recorded in `docs/EVALUATION.md` as user-performed.

**M13 (completion sprint)** - assessment in `docs/EVALUATION_STRATEGY.md` (dataset profiled read-only: 22 listed pairs within 2 edits, mostly one maker's sequences; 45 rows corroborated by one ingredient word; 138 names without strength; 842 one-digit misreads of the 27 short keys end as no match). Changes:
- **D-027 alert-side check** (`decision.alert_action_check`, `Decision.action_check`, `matching.listed_neighbours`, `app.py`): every alert says to compare the printed batch character by character, and product, strength and manufacturer, with the listed record; the batch read is shown next to the listed batch; listed neighbours are named. Alerts not delayed; outcomes unchanged (the 220-row test is unchanged and passes).
- **D-028 metrics** (`medcheck/evaluation.py`, `scripts/evaluate.py`): results awaiting confirmation are their own category; on listed packs they are potential misses; batch strings compared on the comparison key.
- **Fixtures** (`scripts/make_demo_images.py`, new `scripts/run_fixture_check.py`): 7 synthetic fixtures with an in-frame red "TEST FIXTURE - SYNTHETIC - NOT A REAL MEDICINE" banner and a manifest; new neighbour fixture (serial 113 / 118); fixture runs go to `evaluation/results/fixtures/`, never with real-photo runs. Fixture check: 7 of 7 documented results through the real OCR (synthetic; not accuracy).
- Docs reconciled: stale held-out statements, MATCHING distance (2 for 6+ characters, as coded), PROJECT_SPEC/EVALUATION evidence categories (D-014 still OPEN), pandas note, engine-unavailable message, README demo table.
- Tests: `tests/test_alert_check.py` (new), `tests/test_evaluation.py`, `tests/test_demo.py` extended.

## Test results (last run)
- **Competition finalisation (AU-1/AU-5, held-out wording), main venv:** `pytest -q` -> **461 passed** (443 baseline + 16 in `test_photo_alert_preserved.py` + 2 in `test_ui_scene_story.py`), run after the documentation edits. Also run: `scripts/build_dataset.py --check` -> OK; synthetic fixture check (output written outside the project) -> 7 of 7 documented results (synthetic, not accuracy); `AppTest` start of `app.py` in normal and `MEDCHECK_PLAIN_UI=1` modes -> no exception; a fresh server answered `/_stcore/health` ok and the page 200, listening on 127.0.0.1 only. No browser-based visual check was run by me for this change.
- **After the post-M16 documentation baseline, main venv:** `pytest -q` -> **443 passed** (107 s). Also run: `scripts/build_dataset.py --check` -> OK (committed dataset and manifest exactly reproducible). Only documentation changed in this step.
- **After M16, main venv:** `pytest -q` -> **443 passed** (107 s, run after the documentation edits, immediately before the commit).
- **After M13, main venv:** `pytest -q` -> **359 passed** (124 s). Fixture check `scripts/run_fixture_check.py`: 7 of 7 (synthetic). Live app: `/_stcore/health` = ok, listening on 127.0.0.1 only, page 200.
- (Older) **After M12 (run after the reserved-photo evaluation), main venv:** `pytest -q` -> **343 passed** (77 s).
- (Older) After M11: 343 passed (70 s).
- (Older) After M10: 322 passed.
- **After M10, main venv:** `pytest -q` -> **322 passed** (217 s on a loaded machine).
- (Older) **V2 before the review, fresh venv**: 294 passed.
- **V2, fresh venv built only from `requirements.txt` + `requirements-ocr.txt --no-deps`**: `pytest -q` -> **294 passed** (140 s). `pip check` reports only the expected `opencv-python` note for rapidocr-onnxruntime.
- (Older) **Main venv after M7**: `pytest -q` -> **204 passed** (about 117 s). Earlier fresh-venv run before M7: 194 passed.
- (Older) **Fresh venv built only from `requirements.txt`** (before M7): `pytest -q` -> **194 passed** (about 34 s).
- Live app: `streamlit run app.py` started, `/_stcore/health` = ok, socket on 127.0.0.1 only.
- Not run: any evaluation on real photographs.

## Known blockers
None.

## What remains (needs the owner or real data)
1. **Confirm the reference batches and T008 on the physical packs** (see M9 open items), then add `ground_truth.csv` labels (`scripts/set_ground_truth.py`) and rescore.
2. **D-007 expiry policy**: unchanged (disabled). Dates are being read (7/7 on the development set) but not used.
3. **Held-out run**: done once in M12; those photos are spent. Any future held-out claim needs a fresh, labelled set.
4. **D-014** (OPEN, pending further evaluation planning): decide between the original 60-image proposal and the evidence-category revision in `docs/EVALUATION.md` (or a combination; neither is approved or executed), settle the sample, labelling and consent plan, then collect fresh packs labelled from the physical pack before any accuracy claim.
4a. Post-demonstration (need evidence): conflicting-manufacturer rule, product evidence restricted to the pack region, human-confirmation study, date agreement and confirmation before D-007.
5. **Independent architecture and test-coverage audit** of the M16 implementation (inputs: `docs/ARCHITECTURE.md` sections 9 and 12; first measure coverage, which has never been measured). The Antigravity review per `docs/REVIEW_PROCESS.md` (suggest M3, M5, M9) is part of this.
6. Possible improvements (need evidence from labelled photos): deskew/perspective, speed (the cascade costs about 14 s per photo), reading batches hidden by embossing, a dark-ink-on-gold strategy.

## Verified environment
Windows 11, Python 3.13.5, Tesseract 5.5.3 (`eng`, `osd` only), Git 2.56.1, streamlit 1.67.0, opencv-python-headless 5.0.0.93, numpy 2.5.4, pillow 13.0.0, RapidFuzz 3.14.6, pytest 9.2.0.

## Next action
Approve and commit the documentation baseline, then run the independent architecture and test-coverage audit (`docs/ARCHITECTURE.md` section 12). Before any merge of `ui-redesign` into `master`: the demonstration-laptop rehearsal.

Owner (16 Nov): poster from `docs/POSTER_FACTS.md`; rehearse the demo (README "Demonstration"); print fixtures with the banner visible. After the summit: D-014 decision, confirm reference batches on the physical packs, items 4-4a.

(Older) Owner: confirm the reference batches and T008 on the packs; then decide whether to run the held-out photographs.

(Older) Owner: decide D-022 (RapidOCR dependency) and confirm the 7 reference batches against the physical packs. Then implement V2 per `docs/OCR_INVESTIGATION.md` section 9 (parser first).

(Older) 
Owner decisions D-007 and D-014 (above); then the Antigravity review.


## 2026-12-06 - Stage S1: read result aloud (D-035)
Added `medcheck_ui/speech.py`, `medcheck_ui/assets/speech.js`, `tests/test_ui_speech.py`, `docs/READ_ALOUD.md`; `app.py` mounts the button after the status banner (optional; any failure is swallowed so a result is never hidden). 14 new tests pass locally with a stub for the missing `rapidfuzz`; the Streamlit-based suites could not be run in this environment (streamlit not installed) and are left to CI. Not verified: a real browser, real voices.


## 2026-12-06 - Stage S2: capture guidance (D-036)
Added `medcheck/capture_quality.py`, config thresholds (UNCALIBRATED), `tests/test_capture_quality.py` (15 passing locally), `docs/CAPTURE_GUIDANCE.md`; `app.py` shows advice under the preview. Open: measuring warnings against the known-unreadable development photos (photos are not in the repository) and the false-warning rate on good photos.


## 2026-12-06 - Stage S6 (document only): fresh-set protocol
Added `docs/FRESH_SET_PROTOCOL.md` (draft, not executed, D-014 still OPEN). Needs photos, consent and a labeller from the owner; no number was produced.
