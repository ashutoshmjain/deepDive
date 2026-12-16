# Issue 246 Replace Audio HTTP 500 + persistent copyable messages
2026-12-16 09:29 PST POST /api/podcast/replace_audio 500 twice after file picker.
Root cause: server.py `from datetime import datetime`, Issue 243 uses `datetime.datetime.now()` at replace archive timestamp and accept-audit timestamp -> AttributeError before archive/import.
Fix both to datetime.now(), endpoint-level regression replace+accept, no partial archive/idempotent retry.

## Standing rule — persistent copyable messages
All success/failure/status messages must stay visible until dismissed and allow copy (selectable text and/or Copy button), like publish messages. No transient toast-only errors. Apply Replace/Transcribe/Audit/Accept; audit toast-only paths in scope.
Accept replace imports new 254 audio, transcribe/audit/accept proceed, error message persists/copyable, smoke pass.


## Build Summary
- **Date**: 2026-12-16 (WSL, agy)
- **Root Cause**:
  - `ingest/server.py` imports `from datetime import datetime` (line 24), so Issue 243's `datetime.datetime.now()` calls in `POST /api/podcast/replace_audio` and `POST /api/podcast/accept_audit_and_reseed` raised `AttributeError` (HTTP 500) before archiving/importing or saving `audit_accepted_at`.
  - `cockpit.html` `showToast()` auto-dismissed after 2.5s with no Copy or Dismiss controls, causing error messages to vanish before the user could read or copy them.
- **Changes**:
  - `ingest/server.py` (mirrored to `mdIngest`):
    - Fixed both `datetime.datetime.now()` calls to `datetime.now()` (`%Y%m%d_%H%M%S_%f` for archive disambiguation on immediate retry, `.isoformat()` for `audit_accepted_at`).
    - Validated base64 decode (`validate=True`) and non-empty audio payload before creating any archive folder or moving files (zero partial archive on bad payload), and made `_archive_file` idempotent on retry.
  - `ingest/cockpit.html` (mirrored to `mdIngest`):
    - Upgraded `#toast` / `showToast(msg, opts)` to persistent copyable status banners (`user-select: text`, `Copy` + `✕` Dismiss buttons, severity styling, zero auto-hide timeout).
    - Added `setPersistentStatusBox(containerId, msg, level)` with selectable text + Copy + Dismiss buttons and wired Replace, Upload, Transcribe, Audit, and Accept paths to it (eliminating transient toast-only errors in scope).
  - `ingest/tests/test_issue_246_replace_audio_and_messages.py` (new, mirrored to `mdIngest`):
    - Live `IngestRequestHandler` HTTP endpoint regression tests for invalid payload (no partial archive), `POST /api/podcast/replace_audio` (HTTP 200, archives old files, imports new, no reseed), idempotent retry, and `POST /api/podcast/accept_audit_and_reseed` (HTTP 200, places stings, reseeds hub/local `plan.json`), plus persistent copyable UI & `node --check` assertions.
- **Verification**:
  - Unit tests (`test_issue_246_replace_audio_and_messages.py`, `test_issue_243_clip_audit.py`, `test_cockpit_js_syntax.py`): **6/6 PASS**.
  - `python3 scripts/smoke_regression.py`: **PASS (17/17 checks, 0 failed)**.
  - Pre-existing dirty-tree residue left untouched in both repos.
