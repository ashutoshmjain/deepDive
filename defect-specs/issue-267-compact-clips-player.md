# Issue 267 — Compact clips player: equal-height panes desktop, player-first mobile

## Evidence
- User screenshot 2026-12-22 ~13:52 PT, deepdive.shutri.com/252.html: left clip list (252-0..252-14) hangs below player/social buttons; more titles coming (252-15+). Mobile: titles stacked on top, player below.
- Mock approved direction 2026-12-22: defect-specs/mocks/issue-267-compact-clips-player-mobile.html. User: left and right panes same height; mobile mock shown.

## Fix requirements
1. Desktop: left list height = right pane height (player + social bar), list scrolls internally; page height unchanged as clips grow. Active clip auto-scrolls into view on select/load.
2. Mobile (≤640px or existing breakpoint): player first, social bar under player, clip picker below as scrollable list with capped height; no title stack pushing player down.
3. Generator-first: change clips_player generator (ingest/clips_player.py) + carousel_sync player rebuild path so every episode page (252, 253, future) gets compact layout; regenerate existing player pages idempotently, titles/socials/order unchanged.
4. No autoplay, native controls, caption/footer bar unchanged. Real Publish gate unchanged (GitHub-tracked MP4 set drives list).
5. Tests: generated HTML/CSS asserts equal-height scroll list desktop, player-first order mobile, clip count/titles unchanged, idempotent regeneration. Full suites + smoke both repos, fanout mirror, residue report.
6. Build Summary appended before commit/push; spec/mock deepDive only, mdIngest code mirror.
7. Manual test: user desktop 252 page + mobile width; list scrolls, panes equal, player first on mobile.

## Acceptance
- 252 page desktop: panes equal height, list scrolls, 15+ clips no page hang.
- Mobile: player visible first, picker below scrolls.
- Tests/smoke/mirror/residue reported.

## Out of scope
- Clip titles/order, social links, Publish gate, mouse-trail (parked 2026-12-22), other mdbook pages.

## Build Summary (2026-12-22, one builder)

Generator (`ingest/clips_player.py::render_player_block`, the only layout source — pages and the publish sync both consume it): flex row now `align-items: stretch`; list pane `min-height: 0; overflow-y: auto` so it scrolls internally; JS `oph_clip_fit()` caps the list at the stage's rendered height on parse/load/resize (exact equality desktop; cleared ≤640px where the CSS `max-height: 220px` cap governs); `oph_clip_select` and init scroll the active button into view (`block: nearest`). Mobile (≤640px, existing breakpoint): `column-reverse` puts stage first, socials under it, picker below capped. Socials bar moved inside `.oph-clipstage` under the caption between `OPH_SOCIALS_START/END` markers (required by req 1–2: right pane = player + social bar; content/socials/order byte-identical otherwise). No autoplay, native controls, caption, footer bar unchanged; Publish gate untouched.

Sync path (`ddma/carousel_sync.py::_sync_player_page`): trailer extraction reads the OPH_SOCIALS markers first, legacy after-script split as fallback — old pages still sync, rebuilds emit the new shape. `src/252.md` (15 clips) + `src/253.md` (5) regenerated via the generator CLI; rerun reports `changed: False` (idempotent).

Supersession note: `test_trailer_socials_preserved_after_strip` pinned socials-after-script; updated to the new pin (socials inside stage, before script, markers present).

Verification: new `ingest/tests/test_issue_267_compact_clips_player.py` 7/7 (desktop CSS, mobile order + cap, socials-in-stage, fit/autoscroll JS, clip set/titles unchanged both eps, pages == generator output, idempotent migrate). deepDive: ingest 114 passed + 2 narrative (stash-proven pre-existing); ddma 499 passed + 223/v5 (stash-proven pre-existing). mdIngest: ingest 93 passed + 27 skipped (src pages deepDive-only) + same 2 narrative; ddma 497 passed + same 2. Smoke 17/17 both repos; `check_fanout.py` All pairs in sync. No Mosaic, no Publish, no distribution. Residue untouched (7 user plan files in deepDive; untracked 253-5.mp4 etc. left alone). Manual test left to user: 252 desktop + mobile width after deploy.
