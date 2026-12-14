# Corrected canonical D4 publication

Publication is authorized as a normal fast-forward commit/push; Git history is not rewritten. This report records validation before publication, on branch `review8-fail-closed-d4` at `97cbcff0f9bd1d96acd2245c841534d5a4bc890a`. The publication commit is recorded in Git. Earlier Review 8 fail-closed tool edits are retained. Sources: git_log.txt; git_status.txt; git_diff_summary.txt.

## Superseded versions

The redundant on-disk archive was removed at the user’s request. Superseded versions are available in Git commit 97cbcff without duplicate result files in the current checkout. The eight baseline file hashes were verified directly against Git objects. The former correction command now forwards to the current generator; its original implementation is in Git. Sources: preflight.json; verification.json.

## Canonical files

The four refusal_aware CSVs under results/review7/ now use the verified existing Review 8 per-slot scores. The scoring fields, including in_window, are unchanged from that rebuild; metadata joins add explicit outcome-feasibility flags. Canonical attacker tags use refusal_aware. The wrapper refusal_aware_rebuilt.py regenerates canonical outputs without private inputs; refusal_aware_rebuilt_source.py is a byte-identical copy of the original Review 8 scorer. Optional --rescore requires the original private inputs and was not run in this promotion. Sources: refusal_aware_rebuilt_provenance.json under results/review7/; verification.json.

The D4 report and README pointers describe the current generator. Old correction JSON/audit metadata and raw frozen scores remain research audit records, not obsolete canonical result copies. Scope is G1 only; superseded canonical G2 rows are in Git, not silently relabelled as rebuilt results. Source: git_diff_summary.txt.

## Verified canonical numbers

Zero outcome-feasibility exclusions are distinct from the retained original width-window misses. Neither the true name nor any other candidate was forced into a width window.

| Class | Fixed slots | Outcome exclusions | Window misses retained | Weighted end-to-end top-10 % [95% CI] | Historical top-10 % |
|---|---:|---:|---:|---|---:|
| class_0.5em | 362 | 0 | 22 | 21.71 [17.77, 25.89] | 16.22 |
| class_1em | 349 | 0 | 14 | 18.85 [14.99, 22.90] | 13.61 |
| class_2em | 323 | 0 | 2 | 19.59 [15.81, 23.76] | 14.35 |

Sources: canonical results/review7/refusal_aware_per_slot.csv and refusal_aware_end_to_end.csv; Git commit 97cbcff for the historical comparison; canonical_verification.csv. All rates cover 422 primary slots, natural-mix weighted G1, window ±0.25 pt. The superseded extra T3 exclusions on slots retained by the plain attacker were 80, 77 and 69; the rebuilt extra counts are zero. Source: canonical_verification.csv.

## Preservation and replay

The public replay passed all 11 tables. Protected Table 1–4 data, plain scores, raw refusal_aware rows, sealed protocols and unrelated baseline files match Git commit 97cbcff byte-for-byte. Prior Review 8 research evidence is retained. Sources: verification.json; public_replay/replay.json. Table 2 preservation is a hash check; the public script does not independently rebuild it.

## Checksums and privacy

Root and nested indexes cover the current public files, without redundant archive copies. Run the root check from the repository root, and the nested check from results/review7. Checksum results are recorded in checksum_results.json. Protocol hashes are unchanged. Privacy results are in privacy.json. Private PDFs, name strings, Census index mapping and salt are excluded.

## Limitations

No requested step was blocked. This promotes the existing verified rebuild rather than fitting or rescoring a new attacker. Historical logs/metadata in Review 7 and Review 8 describe their original snapshots; the current canonical D4 mapping is the new provenance JSON and report section.

## Git diff summary

```text
README.md                                    |   23 +-
 SHA256SUMS                                   |  135 +-
 results/review7/README.md                    |   11 +-
 results/review7/SHA256SUMS                   |   17 +-
 results/review7/refusal_aware_by_outcome.csv |  119 +-
 results/review7/refusal_aware_end_to_end.csv |   47 +-
 results/review7/refusal_aware_gain.csv       |   47 +-
 results/review7/refusal_aware_per_slot.csv   | 3800 +++++++++-----------------
 results/review7/refusal_correction.py        |   46 +-
 results/review7/report.md                    |   72 +-
 rwaudit/__main__.py                          |   13 +-
 rwaudit/fix.py                               |  116 +-
 12 files changed, 1641 insertions(+), 2805 deletions(-)
```

