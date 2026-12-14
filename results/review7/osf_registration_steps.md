# Optional author-only registration steps

No account, project, registration or external timestamp was created. These are offline instructions; the current OSF UI was not queried. Do not backdate a later submission or describe it as preceding the run.

1. Sign in to OSF and create a new project (or use an appropriate existing project).
2. Upload the root `PREREG.md`, `results/review7/prereg_hashes.json`, `36b4239b15efdd6cb08076e709dfc8ccee94a599e3893ea1d1b87dc42071a622_READY.md` and the reviewed public code/aggregate manifest. Verify the exact protocol bytes with `shasum -a 256 PREREG.md` before uploading. Do not upload source PDFs, images, original fonts, private salt, credentials, names or source-document identifiers.
3. Open Registrations, choose **Open-Ended Registration** (or the current equivalent if labels have changed), describe the protocol-versus-exploratory distinction, hypotheses H1–H4 and original held-out provenance, and attach the exact protocol and hash record.
4. Use honest timing wording: “Review 7 was locally sealed at UTC 2026-12-13T13:39:49.159412+00:00 with SHA-256 36b4239b15efdd6cb08076e709dfc8ccee94a599e3893ea1d1b87dc42071a622 before the new repair/attack run. The local calendar date was 14 December 2026 in Australia/Melbourne. This registration was submitted later on [actual OSF date/time]; it does not independently timestamp the earlier local seal or make the informed rerun confirmatory of the original paper. Earlier Review 5/6 results informed the hypotheses.”
5. Review visibility/embargo and files. Submit yourself when satisfied. Record the actual registration URL/identifier and timestamp in [OSF-ID]; leave it unfilled until submission. A project identifier alone is not a registration identifier.

A free optional OpenTimestamps alternative and commands are documented in `results/review6/osf_registration_steps.md`. Obtain approval before any network stamping, upgrade, verification or package installation. A proof submitted now cannot establish an earlier date than its eventual timestamp. No such command was executed here.
