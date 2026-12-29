# Issue 288 — New published clip missing manifest/pages

## Evidence
- 253-7-vertical published commit a8edc17, distributed all six 2026-12-28.
- Live player.json 0-6 only, deepDive 253 page 0-6, Infographics no 7. Checked 2026-12-28 16:32 PT.
- 287 fixed tracked-vertical downgrade 253-6, not new-clip insertion.

## Requirements
1. Root-cause trace Publish vertical 253-7: flag/file/commit vs player.json/page generation, why new num excluded.
2. Publish atomically adds new clip vertical to player.json + episode page; Infographics consumes same.
3. Guard refuse publish if manifest lacks published clip or page srcs != manifest.
4. Repair 253-7 manifest/page, redeploy check both.
5. Tests new-clip publish, suites+smoke both, mirror, residue, Build Summary.
6. Manual next clip publish appears both pages.

## Out of scope
- Social, pre-253, redesign pickup.

## Build Summary (Issue 288 — commit hashes in the job report below)
Req 1 root cause: publish commit a8edc173 contains ONLY the mp4 +
src/.../253/plan.json (plan flag vertical_published=True set, file
253-7-vertical.mp4 tracked, 4,003,775 B) — no player.json, no page. The
manifest/page sync never ran or produced no change: publish-vertical
computed the manifest while the new file was untracked (tracked-only
website set), and/or the publish was served by a stale curator predating
the stage-before-manifest fix. Whether the server was pre-283 or 283-epoch
is immaterial — both shapes produce the observed commit.
Req 2 atomicity: no new refusal logic (287's stage-before-manifest + fatal
sync refusal + post-write downgrade guard already fix the code path; do-no-harm).
New in 288: CURATOR_CODE_SHA stamp (module-load `git rev-parse --short HEAD`,
"unknown" fallback) added to the publish-vertical success JSON, so a future
stale-server publish is diagnosable from the response.
Req 3 guard: assert_no_tracked_vertical_downgrade reads on-disk player.json;
verified flagging a stale disk manifest (new 288 test).
Req 4 repair: write_player_manifest + sync_episode_carousel on 253 ->
added: [7], total_clips 8, guard []. Diff is additions-only: player.json +6
lines (clip-7 vertical entry), src/253.md +2 (clip-7 button + OPH_CLIPS_253
entry). Live site still serves pre-repair state until redeployed (repair is
committed state only).
Req 5 tests: new ddma/tests/test_issue_288_new_clip_manifest_missing.py
(4 tests pass: untracked-excluded/staged-included ordering, end-to-end
write+sync+guard, stale-manifest detection, sha presence). Goldens updated
to the 8-clip all-vertical 253 truth: 286 manifest test, 264 page-shape
test, 260 GOLDEN_253/FORMATS_253/button-count/active-list. Suites: ddma
707 passed + 1 pre-existing failure (223 duration pill, fails on clean HEAD
too); ingest 115 passed + 2 pre-existing failures (narrative_streamline
transcribe/mdbook, fail on clean HEAD too); smoke deepDive 17/17 PASS (mdIngest smoke after mirror).
check_fanout.py: to run after mirror. Residue untouched (all pre-existing
M/?? entries left as-is).
Req 6 next-clip publish: left as a manual user check (no Mosaic/Publish
run in this job).
Guardrails held: ep 253 only; no Mosaic runs; no substitutions; no
auto-assemble/push; root plan files uncommitted.
