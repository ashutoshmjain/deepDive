# Issue 239 Cockpit right pane cleanup
Screenshots 2026-12-15 18:39-18:42 PST check last three Windows Screenshots reference only.
Remove distribution/publishing panels: Long-form Video Master push, Nostr Pipeline, push audio/video. Distribution is Muse Media Pipe, not app.
Remove Gemini Music Director; Gemini no longer used.
Keep Source Audio/transcribe and Master Podcast render/status.
Accept right pane production only, no Gemini/distribution controls, smoke pass.
Keep top Podcast Generation & Distribution panel and Sync dd_hub/inputs (sync untested).
Mock is simplified card/button layout, not pixel copy; preserve existing visual style/components, only remove named panels and keep named panels in order: Podcast Generation & Distribution, Sync dd_hub/inputs, Source Audio, Master Podcast Audio.
