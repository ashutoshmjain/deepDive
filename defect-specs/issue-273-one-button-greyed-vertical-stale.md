# Issue 273 — One button greyed on kind change + vertical stale across clips

## Evidence
- Screenshot 2026-12-24 05:20 PT Beats Ep253 P0 Anchor slot, vertical panel shows P1 video, text "No vertical render yet — press Render Both", Publish vertical greyed.
- User: button stays greyed even when changed Manim kind Anchor -> TOC. Vertical video from clip1 shows in all clips up to P6.

## Requirements
1. One button enablement recomputed on kind/configurator change; TOC selected with items enables Design+Render+Merge even without stored storyboard. Disabled only explicit reason shown persistent.
2. Vertical panel per-clip: switching clip clears/reloads that clip's vertical state; no P1 video under P0/P2-P6. Absent state no player or placeholder, never stale file. Cache-buster/clip key.
3. Stale text updated: no "press Render Both" (button gone), name one button.
4. Tests kind-change enable, clip-switch vertical isolation, absent state, suites+smoke both, mirror, residue, Build Summary.
5. Manual P0 Anchor->TOC button enables; P0-P6 vertical each own/absent.

## Out of scope
- Patch/Publish/Mosaic/social/layout.

## Build Summary (2026-12-24, deepDive 273 / mdIngest mirror)

STATUS — COMPLETE. All three requirements built, verified in suites + live on an isolated probe.

1. **Gate recompute on kind/configurator change (`ddma/beats.html`).** New `computeOneButtonGate()`: enabled when a stored design exists OR the configurator is submittable (TOC needs >=1 item; formula needs an equation ref or a non-empty catalog; anchor/diagram/links always submittable). Disabled carries an explicit reason (`No stored design for Part N — ...`). `refreshOneButtonGate()` is called on every kind/field change via the single funnel `updateConfiguratorPromptIfClean()` (kind select, equation picker, link select, TOC/anchor/diagram/directive inputs, TOC prefill) and on chapter select. `applyOneButtonGate()` shows the disabled reason persistently in the `#lf-drm-progress` line under the button (not just the hover title). `designRenderMerge()` consults the same gate (refusal = the gate reason, no fetch) and sends `force_regen: freshCast` (false when a stored design exists — consume it; true only for a fresh cast from the configurator). After a fresh-cast run lands, `lfConfigState.has_storyboard` flips true so the gate recomputes to enabled.
2. **Vertical per-clip isolation.** Root cause confirmed in code: `removeAttribute('src')` leaves the last frame painted, and the player/wrapper stayed visible in every non-done state — so P1's frame showed under P0/P2–P6. Fix: `resetVerticalPanel()` runs synchronously on every panel entry (pause, drop src, `load()`, hide video + `#lf-vertical-video-wrap`, "Loading vertical state…"); all non-done branches `clearVideo()` (same + hide); the done branch `showVideo()` with a `&v=<bytes|duration>` cache-buster keyed per clip (`vertical_video` endpoint ignores the extra param); an isolation guard at the top of `refreshVerticalPlayer` drops any call for a non-active clip; a stale-fetch guard in `renderClipManimPanel` returns early when the user moved on mid-fetch. Absent state = no player (hidden video + wrapper), never a stale file or frame.
3. **Stale text.** "press Render Both" → "press Design + Render + Merge" (vertical absent state + publish tooltip); server/client refusals naming the removed button updated ("select a Manim kind in Beats Studio first" in `beats_server.py` rerender pre-check and the curator's rerender branch; vertical 404 → "run Design + Render + Merge first").
4. **Server (`ddma/beats_server.py`, mirrored).** The rerender pre-check now refuses only when there is truly nothing to design from (no storyboard AND no configurator kind AND no explicit fresh cast) — a kind-carrying fresh cast from the configurator proceeds to the curator's deterministic fresh-design path (kind/toc_items honored).

TESTS: new `ddma/tests/test_issue_273_one_button_vertical_stale.py` (20 tests — 9 gate node-harness incl. design-landed re-enable, 7 vertical node-harness incl. wrong-clip no-paint and stale-frame clearing, 4 server/curator/static source pins). Retargeted: 272 `test_pipeline_never_casts_fresh` (conditional `force_regen: freshCast`), 270 harness (+`lfActiveClipNum`/`normClipNum`/`pause`), 271 sizes harness (same), 143 panel harness (same globals). Full runs deepDive: ddma 587 passed + 1 pre-existing 223 pill (curator.html, untouched, same cp1252 env signature); ingest 114 passed + 2 pre-existing narrative; smoke 17/17 PASS. mdIngest mirror: ddma 585 passed + same 223; ingest 93 passed + same 2 narrative; smoke 17/17. `check_fanout.py`: All pairs in sync. Live probe on isolated port 18001 (server since stopped): P0–P6 each show their own vertical state, no P1 frame under other clips; P0 with TOC+items and no storyboard enables with the fresh-cast reason; absent clips hide the player with the one-button text.

DEVIATIONS: none. No Mosaic/Manim runs (fresh-cast path verified by gate logic + server pre-check, not by running a design), no Publish click, no plan/storyboard/media writes; user residue untouched (root plan.json, 252/253 plans + storyboards, 253-5.mp4, vf_1.txt files, mdIngest clips/temp png/vf_1.txt).
