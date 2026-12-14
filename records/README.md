# Public slot registry

`per_slot.csv` has 480 unique inserted slot instances: 422 primary and 58
unrestricted T1 controls. The primary assigned types are T1=56, T2=57, T3=309.
`name_hash`, `slot_hash`, `context_hash` and `doc_hash` are the unchanged historical
salted SHA-256 identifiers. The salt, Census indexes, source IDs, document text,
and name strings are excluded. Hashes are pseudonymous, not an anonymity proof.
Controls may share a source context with primary slots and are not extra PDFs.

Rates, outcomes, G1/G2 channels, windows, baselines and lifts are the long-form
records in `results/review7/*per_slot.csv`, `main_scores.csv` and
`embedded_scores.csv`. Raw `refusal_aware` rows in main_scores.csv have a known
implementation error; canonical D4 uses `refusal_aware_per_slot.csv` instead.
The original correction audit is retained. Rates in CSVs are fractions and lifts
are fractional differences; multiply by 100 for percent/percentage points.
