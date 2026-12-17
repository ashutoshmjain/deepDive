# Issue 253 Windows Antigravity test hardening
2026-12-17 Windows mdIngest ef74a43: ingest 71 pass/1 fail/6 skip; ddma 406/16/6 +2 collection; smoke14/17.
Root causes: ddma.py Tuple NameError breaks11; Windows node -e command length3; settings.json fixture leak2; POSIX venv path1; cv2 missing1; narrative starting/running1; Draft ready timeout; mdbook font404s; smoke residue ddma/projects.
deepDive Windows pull blocked stale residue 26, 4 conflicts; do not stash/delete without user decision/backup.
Fix code/test Windows portability, mirror both, full smoke Windows+WSL. History lesson missing remote—push separately if approved.
