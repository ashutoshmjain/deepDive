# Issue 291 — Slice A shared header + status strip

Parent Issue 290 architecture. Evidence ux-review 2026-12-28.

## Requirements
1. Shared header all three: brand app name, episode select same component/options, nav Workspace/Cockpit/Cutroom/Beats/Docs current filled.
2. Status strip under header: Episode · locked n/m · vertical published n/m · master none/ready · page synced n/m, one manifest source, same numbers all apps.
3. Palette: orange selected, purple primary, green complete, amber partial, red blocked, grey unavailable.
4. No behavior/Mosaic/Publish change, older episodes protected, flag/fallback.
5. Tests header parity/status derivation, suites+smoke both, mirror, residue, Build Summary.
6. Manual all three same header/strip numbers.

## Out of scope
- Gating/dedupe/player (Slices B-D), Electron migration.
- Brand title exactly "Beats Studio", not SHUTRI BEATS.

## Build Summary (commit hashes in the job report below)
Req 1 shared header: brand per app (Cockpit COCKPIT, Cutroom Cutroom, Beats
SHUTRI BEATS renamed to Beats Studio); EPISODE select in all three (Beats
#beats-ep and Cutroom #topEpisodeSelect keep existing backends/behavior;
Cockpit gains #cockpit-ep routed through the existing loadEpisode tree path
via the header_status src_files map, revert-on-no-match); nav order
Workspace/Cockpit/Cutroom/Beats Studio/Docs in all three with exactly one
orange-filled (#f97316) aria-current self pill (non-link span, no navigation
change).
Req 2 strip: new ddma/header_status.py, one read-only derivation for all
three servers (locked n/m, vertical n/m over mosaic-run set, master
ready/none hub-first, page n/m vs manifest or None pre-player). 253 renders
exactly the mock (Locked 8/16, Vertical 8/8, Master none, Page 8/8); 248
renders locked 5/23, vertical 0/5, master ready, page grey n/a; missing ep
-> ok:false (red blocked). Endpoints: /api/beats/header_status (Beats),
/api/header_status (Cutroom, Cockpit). Fallback: endpoint/server failure ->
grey "unavailable", header unaffected. No behavior/Mosaic/Publish change.
Req 3 palette: orange selected (#f97316), green complete (#16a34a), amber
partial (#d97706), red blocked (#dc2626), grey unavailable (#9ca3af);
purple primary (#7c3aed) reserved for the Slice B primary action (no primary
button exists in Slice A).
Req 4 older episodes protected: derivation is episode-generic; no <253 page,
manifest, or data file touched; state rules (m==0 or n==0 grey, never
misleading 0/m for pre-player pages).
Req 5 tests: new ddma/tests/test_issue_291_header_status.py (13 pass) —
derivation incl. mock-exact 253, parity (brand/select/nav order/current/
strip/core byte-identical across pages), wiring intact, added script fetches
only header_status, node --check clean. Contract change surfaced: Issue 238
4-button/no-self-link rule superseded by this spec+mock — 238 test updated
minimally (5 items, current-filled self, header select in brand row; SHUTRI
ban and episode preservation intact).
Req 5 suites: deepDive ddma 724 pass + 1 pre-existing fail (223, fails clean
HEAD), ingest 115 pass + 2 pre-existing fails (narrative_streamline, fail
clean HEAD), smoke 17/17 PASS. mdIngest: 291 derivation tests skip
(no plans, code-only — correct), parity tests pass; ddma 701 pass + same
223, ingest 95 pass + same 2, smoke 17/17 PASS. check_fanout.py: all pairs
in sync. Residue untouched (20 pre-existing deepDive; mdIngest scratch only).
Req 6 manual check left to the user (same numbers/strip in all three apps).
Guardrails held: no Mosaic/Publish/social; no episode-page content edits;
root plan files uncommitted.
