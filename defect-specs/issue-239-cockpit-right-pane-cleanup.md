# Issue 239 Cockpit right pane cleanup
Screenshots 2026-12-15 18:39-18:42 PST check last three Windows Screenshots reference only.
Remove distribution/publishing panels: Long-form Video Master push, Nostr Pipeline, push audio/video. Distribution is Muse Media Pipe, not app.
Remove Gemini Music Director; Gemini no longer used.
Keep Source Audio/transcribe and Master Podcast render/status.
Accept right pane production only, no Gemini/distribution controls, smoke pass.
Keep top Podcast Generation & Distribution panel and Sync dd_hub/inputs (sync untested).
Mock is simplified card/button layout, not pixel copy; preserve existing visual style/components, only remove named panels and keep named panels in order: Podcast Generation & Distribution, Sync dd_hub/inputs, Source Audio, Master Podcast Audio.


## Build Summary
- Cleaned up `#right-deck-narrative` in `ingest/cockpit.html` (preserving Warm Sand visual style and exact kept-panel order):
  - **Kept in order**:
    1. **Podcast Generation & Distribution** (updated description to production focus)
    2. **Sync dd_hub/inputs**
    3. **Source Audio (dd_hub/inputs)** (player, speed controls, Whisper model selector, `Transcribe Audio`, status)
    4. **Master Podcast Audio** (`-16 LUFS` badge, `Render Master (-16 LUFS Audio)`, render status, master audio player)
  - **Removed**:
    - **Gemini Music Director** (`#podcast-gemini-deck-card`, `#btn-trigger-gemini-deck`, `#gemini-recs-container`)
    - **Push Audio to dd_hub/audio** outbox/button/mempool warning inside Master Podcast Audio
    - **Long-Form Video Master** & **Push Video to dd_hub/video** (`#podcast-video-deck-card`)
    - **Nostr Pipeline (NIP-23)** (`#narrative-nostr-preview`)
  - Confirmed all JS references to removed IDs already have `if (el)` null-guards (zero console errors).
- Updated stale Gemini assertion in `ingest/tests/test_narrative_streamline.py` and added `ingest/tests/test_issue_239_cockpit_right_pane.py`; mirrored `ingest/cockpit.html` and both tests to `mdIngest` (`check_fanout.py` all pairs byte-identical).
- Verified: 13/13 Cockpit unit tests OK, `python3 scripts/smoke_regression.py` **17/17 PASS** (0 console/page/HTTP≥400 errors).
