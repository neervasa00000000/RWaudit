# Review 7 execution and public evidence

## Current canonical D4

Use `python results/review7/refusal_aware_rebuilt.py --out <new-directory>` from
the RWaudit root. The old `refusal_correction.py` command now forwards to this
generator. Current canonical D4 is the verified G1-only Review 8 rebuild;
previous versions are in Git commit `97cbcff`, without duplicate archive files.
The sections below retain the original study execution record and private-input
requirements; their original no-push instruction describes that historical run.

All new public outputs live here. Run commands from `experiments/v3/realworld/`. The branch stays `v2-experiments`; no commit/push/stash or main/tag/paper change is authorized. Existing private corpora, saved inserted/exact-redacted inputs, assigned names and private salt are dependencies, not public export files. No images, PDFs, recovered text or original font programs are exported. Temporary saved-file round trips and width-array processing caches are outside the public selection and contain no new source assignments.

The fixed production default is `legacy_room_origin=False`; CLI `--legacy-room-origin` restores the former room and finite-field behaviour. Corrected field fills the entire available box-start room; a finite `field_pt` only limits legacy behaviour. T3 re-layout and all existing detector/classifier/geometry tolerances are preserved. `--check-outside` adds a diagnostic only. Every file's flag scope is recorded in `file_metadata.json`; metric records and temporary PDFs also carry flags.

The amendment and code hashes were sealed before new held-out runs. `HASH_READY.md` gives the exact protocol SHA and reproduction command. No external registration was created. Optional honest later-registration steps are in `osf_registration_steps.md`.

Historical tests run unchanged assertions with an explicit legacy wrapper because they include finite legacy-field width assertions. Independent new tests validate default field invariance, fit, single bar/residual removal, saved development compatibility and the outside diagnostic. The first import attempt collided with an existing benchmark package named common; the new helper was renamed before sealing. The first historical run was blocked by sandbox localhost access; all eleven groups passed after approval to start the existing local Stirling container. No external tool download was used.

The frozen runner is `run.py`. Two equivalent runtime accelerations avoid excessive repeated PDF geometry work without editing the frozen core sources: `fast_verify.py` bins planned bars vertically then applies the identical native intersection threshold, and `fast_rules.py` caches pure vertical/horizontal rule lists by the existing immutable drawing snapshot, invalidating after edits. Equivalence and invalidation tests are in `runtime_acceleration.json`. `resume_fast.py` installs them in worker processes. Original and resumed logs remain; checkpoints let completed document tasks be reused. Partial work in interrupted document tasks was not checkpointed per policy and its precise attempt count is unknown.

```bash
# Existing local environment; no network installation is required.
PYTHONDONTWRITEBYTECODE=1 python3 results/review7/test_room.py
# Localhost suite needs the existing Stirling container running.
PYTHONDONTWRITEBYTECODE=1 python3 results/review7/run_old_tests.py

# Use a separate reconstruction checkout/input copy for a genuinely new run.
# Existing completed numeric checkpoints are reused in this accepted checkout.
PYTHONDONTWRITEBYTECODE=1 python3 results/review7/resume_verified.py main
PYTHONDONTWRITEBYTECODE=1 python3 results/review7/resume_fast.py embedded
PYTHONDONTWRITEBYTECODE=1 python3 results/review7/analyze.py main
PYTHONDONTWRITEBYTECODE=1 python3 results/review7/analyze.py embedded
PYTHONDONTWRITEBYTECODE=1 python3 results/review7/refusal_correction.py

# Public-score replay only: no corpus, private salt or candidate attacks.
PYTHONDONTWRITEBYTECODE=1 python3 results/review7/replay.py --out /tmp/review7-public-replay
PYTHONDONTWRITEBYTECODE=1 python3 results/review7/privacy.py --allowlist privacy_allowlist.txt
```

The raw frozen D4 implementation and the original post-seal correction are superseded for canonical D4. The original correction source is in Git commit 97cbcff. The current rebuilt generator removes the incorrect extra T3 fit restriction, retains separate width-window misses, and is also reached through the compatibility command `refusal_correction.py`. D1 uses native HarfBuzz with kern on and ligatures off, but inferred language rather than explicitly forcing English as stated in the amendment; that deviation is recorded. Feasibility excludes missing original programs/glyphs and placement failures without substitutions.

`conclude.py` adjudicates hypotheses and writes the sourced report. `finish.py` verifies hashes/postconditions and writes per-file flag metadata. `SHA256SUMS` covers every output, including the report, except its own unavoidable self-index entry. The report lists all file hashes; its own hash is referenced externally. Final privacy scanning is repeated against the exact export without changing its bytes after checksums. Detector semantics and the existing reviewed word scopes match Reviews 5/6; no new exempt word is added.

Raw `refusal_aware` rows in main_scores.csv are retained audit evidence and excluded from canonical Tables 3/4/common-set tables. Use refusal_aware_per_slot.csv and its derived tables for the corrected D4 implementation. Geometry-rule and raw-anchor caches retain original predicates, thresholds, order and duplicates; tests and source versions are recorded with the runtime acceleration.

The original harness incorrectly imposed the production single-box gate on the intentionally imperfect no-relayout control and stopped one document task. `resume_verified.py` preserves and measures that known control failure, while retaining strict rejection for class/field repair failures. Any rejected production file is explicitly recorded as an operational refusal retaining the exact source observation, never as protected output. Completed checkpoints are reused; the original task exception remains in main_resume3_FAILURE_log.txt.

Detector annotations are deterministically regenerated from the saved exact-redacted PDFs with unchanged frozen detector/classifier code; they were not loaded from a serialized old detector cache. This literal reuse qualification is disclosed. Paired D2 metric and same-slot insertion contrasts, including family intervals, are generated by compare_metrics.py from public score records only.
