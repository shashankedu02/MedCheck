# Fresh labelled set: protocol (stage S6) - NOT EXECUTED

Status 2026-12-06: written, no photo collected, no number produced. This tightens the "Collection (owner decisions still
needed)" and "Reporting rules" sections of `docs/EVALUATION.md`; it does not approve D-014 (still OPEN). Any accuracy claim about a
change (capture guidance, image preparation, multi-frame, a second engine) needs a run of this protocol first. The reserved
photos are spent (`docs/HELDOUT_EVALUATION.md`) and the development photos have been used to look at failures, so neither may
back a new claim.

## 1. Who and what
- **Collector and labeller:** the owner, or a named volunteer. A second person re-labels a random 20% to check the labels.
- **Photos:** real medicine packs the person owns or has permission to photograph; one photo per pack face; no people, no
  prescriptions, no personal labels in frame. Written consent from anyone whose pack it is; the consent record stays outside
  the repository. Photos stay off the public repository (they are not committed; only SHA-256 hashes and labels are).
- **Target size:** at least 60 packs, so each condition below has at least 8 photos. This is a planning number, not a power
  calculation; with fewer, results are reported as counts only.
- **Conditions recorded per photo before any run:** plain print, glare, foil or embossed, vertical text, batch cut by the frame,
  batch on another face, low light, hand-held blur. A photo may carry several tags.

## 2. Labelling (before anything is run)
1. Read the batch by eye from a zoomed, upright crop of the photo. No OCR output is looked at.
2. Record `batch_label` and a tier: `certain`, `probable`, `unreadable`. Only `certain` photos enter batch-accuracy numbers.
3. Where the pack is at hand, compare with the physical pack and record `verified_on_pack` yes/no.
4. Record whether the pack's batch is in the NSQ list (so the alert path is exercised). Include at least 5 listed packs if
   they can be obtained or reproduced from real samples; if not, say the alert path was not exercised.
5. Freeze: hash every photo, commit `labels.csv` and `hashes.csv`, then do not edit them.

## 3. Split (fixed in advance)
Sort photo IDs by `sha256(id + "medcheck-fresh-1")`; the first 50% are **development** (may be inspected and used for design
choices), the rest **held-out** (run once per design and then, if a design was chosen on it, marked spent). The split is
computed by `scripts` code, not by hand, and committed before any run.

## 4. Running
Use `scripts/run_real_evaluation.py` unchanged for the baseline (record commit, dataset SHA-256, engine versions, thresholds).
Each candidate change is one commit, run alone, against the same photos, with its own run folder; no run is deleted.
Photos are re-hashed after the run and must match.

## 5. Reporting (reuses `medcheck/evaluation.py`)
- Per run: exact, **wrong**, abstained, awaiting-confirmation, not found, rejected, system error; `n` printed beside every
  number; Wilson 95% intervals (`evaluation.wilson`).
- Wrong reads are the headline number. A change that raises exact reads but also raises wrong reads is rejected.
- Per-condition table; conditions with n < 8 are shown as counts without percentages.
- A failure catalogue (photo ID, condition tags, what was read, why abstained) committed with the run.
- Never: "accuracy" without n and interval; any claim from the spent photos; any claim that the app detects counterfeits.

## 6. Open points for the owner
Consent wording; who labels; whether to keep photos privately for later reruns; whether D-014 Proposal 1 (60 images) or
Proposal 2 (evidence categories) governs. Until decided, treat this document as a draft.
