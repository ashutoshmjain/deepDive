# Issue 246 Replace Audio HTTP 500 + persistent copyable messages
2026-12-16 09:29 PST POST /api/podcast/replace_audio 500 twice after file picker.
Root cause: server.py `from datetime import datetime`, Issue 243 uses `datetime.datetime.now()` at replace archive timestamp and accept-audit timestamp -> AttributeError before archive/import.
Fix both to datetime.now(), endpoint-level regression replace+accept, no partial archive/idempotent retry.

## Standing rule — persistent copyable messages
All success/failure/status messages must stay visible until dismissed and allow copy (selectable text and/or Copy button), like publish messages. No transient toast-only errors. Apply Replace/Transcribe/Audit/Accept; audit toast-only paths in scope.
Accept replace imports new 254 audio, transcribe/audit/accept proceed, error message persists/copyable, smoke pass.
