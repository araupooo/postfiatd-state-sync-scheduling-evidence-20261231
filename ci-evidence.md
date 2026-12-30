# CI Evidence

Workflows:

- `.github/workflows/evidence.yml` (`generate-evidence`, manual dispatch): runs the harness, a clean-copy rerun with byte comparison, the upstream-pin check, generates `MANIFEST.sha256`, runs a tamper step, regenerates the final manifest including `logs/tamper.log`, and commits `logs/` plus `MANIFEST.sha256`.
- `.github/workflows/verify.yml` (`verify-evidence`, push and manual dispatch): if `MANIFEST.sha256` exists, reruns the harness and byte-compares against `logs/harness.log`, verifies `sha256sum -c MANIFEST.sha256`, checks tamper detection, and verifies the upstream pin.
- `.github/workflows/tamper.yml` (`tamper-abort-expected-failure`, manual dispatch only): appends a tamper line to `harness.py` and runs `sha256sum -c MANIFEST.sha256`. This run is EXPECTED TO FAIL; a red result is the correct outcome.

Hosted run status is reported from the Actions tab run pages; no hosted result is claimed here beyond what those pages show. The upstream-pin step queries the GitHub API and can fail transiently on API rate limits; re-running the job is the remedy.
