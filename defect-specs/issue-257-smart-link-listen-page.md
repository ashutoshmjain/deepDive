# Issue 257 Smart-link listen page
Where deepdive.shutri.com/listen/<N>
Finding raw RSS won't hand off in-app; pod.link dead buttons, no editor.
Fix per-episode page title/cover, only verified Spotify/Apple/Fountain/YouTube Music buttons from dd_hub/episodes/<N>/podcast_urls.json. Button only if URL exists, never dead. Research link.
Verify 254 page buttons exact URLs, missing URL hides button, mobile, X/LinkedIn in-app.

Scope: Episode254 onward only; no backfill old episodes.

## Build Summary (deepDive commit + mdIngest code mirror)
New `ingest/build_listen_pages.py`: builds `src/listen/<N>.md` from
`dd_hub/episodes/<N>/podcast_urls.json` platforms only (Spotify / Apple
Podcasts / Fountain / YouTube Music, in that order) — a platform with no
verified URL gets no button, never a dead link; fallback show URLs never
used on this page; zero verified URLs refused with reason; ep < 254 refused
(no backfill). Page: H1 title (hub `title`, else episode H1, else refuse),
cover `src/img/<N>.png|jpg` when present else omitted, no-JS plain anchors
(no `target=`, in-app webview safe), Research link `../<N>.html`. SUMMARY
nav entry inserted adjacent to the episode line, idempotent. `src/listen/254.md`
built: 4 exact verified hub URLs, no cover (no 254 cover asset exists —
reported, not substituted), research link present; `mdbook build` renders
`listen/254.html` (verified: 4 exact URLs + research link in built HTML;
theme-chrome scripts only, page adds no JS). Deploy = existing mdbook
build/deploy path (not run in this job).
Decisions: YouTube Music IS a button here (differs from inline page
buttons by design — smart-link page is the full hand-off surface); cover
renders only from the existing `src/img/<N>` convention.
Tests: new `ingest/tests/test_issue_257_listen_page.py` (9 tests: exact
URLs+order, missing-platform hides button, zero-URLs/missing-file refuse,
<254 refuses, cover present/absent, SUMMARY adjacent+idempotent, no
script/target, real hub 254 has all 4 verified). Verify: 9/9 both repos;
ingest 78 passed + same 3 pre-existing failures both repos (221 wiring,
2x narrative — untouched code); ddma 455 passed + same 2 pre-existing
failures both repos (223 pill, H2 v5 button — proven on clean HEAD in
Issue 255 job); smoke 17/17 PASS both repos (deepDive needed a font
rebuild first: reused :3000 server served hashed woff2 from a plain
`mdbook build` — rebuilt with `MDBOOK_OUTPUT__HTML__HASH_FILES=false`,
gitignored `book/` only, then 17/17; no listen-related 404). No Mosaic/
transcription/publish triggered. Residue untouched (plan.json x3 + 252
meta/storyboards + 253 dir, pre-existing).
