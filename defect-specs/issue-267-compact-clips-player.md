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
