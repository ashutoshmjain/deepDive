# Issue 256 Windows smoke UTF-8
Where: scripts/smoke_regression.py Windows cp1252.
Finding: crashes UnicodeEncodeError printing results table after checks1-8 unless PYTHONUTF8=1; with it 17/17 both.
Fix: force UTF-8 stdout/stderr in harness, no env workaround.
Verify: Windows smoke no PYTHONUTF8 17/17 both, pytest, mirror, Build Summary before push.

## Build Summary (deepDive commit + mdIngest mirror)
Fix: new `_force_utf8_stdio()` in `scripts/smoke_regression.py` (reconfigure stdout/stderr to UTF-8/errors=replace, best-effort) called first in `main()`; no env-var dependence (source contains no PYTHONUTF8 reference). Same bug family drive-by: `encoding="utf-8"` added to `node --check` stdin pipes in `ddma/tests/test_issue_215_smoke_regression.py` (was failing on clean HEAD: U+2192) and `test_issue_209/219/220` (U+2713) — test-only, zero product risk.
Tests: new `ddma/tests/test_issue_256_windows_smoke_utf8.py` (4 tests: forcer exists/idempotent, called before ArgumentParser in main, cp1252-strict crash vs UTF-8-replace proof on the exact ⏸/— table line, no env-var dependence). Verify: new 256 suite 4/4 both repos; smoke 17/17 PASS both repos with PYTHONUTF8 unset (deepDive needed 3 runs: 2x transient Cockpit check flake `document.body` null mid-navigation — page renders fine per failure screenshot, passed on retry, pre-existing timing sensitivity, untouched by this change); full ddma 455 passed + 2 pre-existing HEAD-proven failures; ingest 69 passed + 3 pre-existing failures (untouched code). Residue untouched (plan.json x3 modified + plan.meta.json/storyboards/episode_253 untracked, pre-existing).
