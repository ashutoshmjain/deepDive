# Issue 256 Windows smoke UTF-8
Where: scripts/smoke_regression.py Windows cp1252.
Finding: crashes UnicodeEncodeError printing results table after checks1-8 unless PYTHONUTF8=1; with it 17/17 both.
Fix: force UTF-8 stdout/stderr in harness, no env workaround.
Verify: Windows smoke no PYTHONUTF8 17/17 both, pytest, mirror, Build Summary before push.
