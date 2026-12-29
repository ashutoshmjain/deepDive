# Issue 292 — Parallel Manim default-on with Cutroom toggle

## History / failure
- Issue 287 built parallel TOC flag-gated default off, plan flag only, no UI toggle. Code review missed it. Live P8 Dec 29: Mosaic finished, Beats No Manim yet, Kind ANCHOR, manual Design+Render+Merge required. Total mess.

## Requirement
1. Cutroom Mosaic click automatically starts Beats Manim/TOC design+render parallel, default ON, visible toggle in Cutroom to disable.
2. Manim (~5 min) completes before Mosaic (~1 hr); progress/status persistent in Cutroom+Beats, reattachable.
3. User can edit TOC lines while Mosaic runs; title edits fast rerender.
4. When Mosaic lands: merge ready one click or auto-merge if TOC unchanged/approved; sting toggle Re-merge only.
5. Independent failure: Manim fail never blocks Mosaic and vice versa, persistent copyable reasons.
6. Tests default-on/toggle/progress/merge, suites+smoke both, mirror, residue, Build Summary.
7. Manual next clip.

## Out of scope
- Mosaic/Publish/social behavior.
- Better design (user Dec 29): Lock in Cutroom makes clip available in Beats Studio immediately. Two parallel threads: Mosaic in Cutroom; user designs Manim in Beats (TOC/Anchor choice), sting toggle, merge when Mosaic lands.
- TOC rule: first line always clip title/clicked item (highlighted on IG/TikTok/YouTube scroll, no intro card).
- TOC edits persist across sting toggle/rerun; never revert to proposal.

## Build Summary (commit hashes in the job report below)
Req 1 default-on + toggle: _maybe_parallel_toc_design now on unless the
clip explicitly opts out (plan parallel_toc:false; _parallel_toc_enabled
helper). New /clip-parallel-manim endpoint (atomic hub-first flag write,
mirror of /clip-lock, never touches runs). Cutroom card checkbox "Parallel
Manim in Beats Studio" before the Mosaic button (mock position), checked
unless flag is False, locked-gated like Mosaic, POSTs the toggle and reverts
on failure. Auto cast skipped when a stored storyboard exists (user design
wins, never replaced). Group id + status persist to the plan (load-fresh,
retry, best-effort, never raises into the Mosaic path).
Req 2 progress persistent + reattachable: new /parallel-design-status
(plan-stored group -> live Beats design_status 5s timeout -> running % /
done / failed with copyable reason; group unknown after Beats restart ->
artifact fallback (done/designed); Beats unreachable -> reported grey, never
fatal; toggle off -> off/idle). Cutroom card status line polls it after
trigger + on card render (self-perpetuating 4s poll while running only) and
shows every state with Mosaic-unaffected wording; errors shown as selectable
text with full reason in title.
Req 3 TOC edits while Mosaic runs: renderManimConfigurator snapshots
unsubmitted TOC items/title/directive when the prior state is the same clip
and the DOM differs from it, and restores them into the rebuilt state (a
finishing parallel design no longer wipes typed edits; never reverts to
stored/proposal). Title edits fast rerender: unchanged existing path —
Re-render (rerender=True) applies toc_items/toc_title overrides
deterministically in-process (apply_configurator_overrides_to_storyboard),
no fresh Gemini design. Verified in code, not re-timed.
Req 4 merge on land: new Merge Mosaic button in the patch bar (mock) with
states from merge_status (needs Manim / waiting… while run absent / one-click
merge via the stored-artifact remerge path when the run lands / Merged ✓ /
Merging… / Retry merge). Auto-merge-if-unchanged stays the existing A5
on-view trigger (inputs_fp-guarded, never same-inputs); user approval stays
the manual merge/remerge click. Sting toggle untouched (still
re-merge-only).
Req 5 failure isolation: hook best-effort (design failure persists a
copyable reason, never touches Mosaic); Mosaic failure never touches the
design (separate pipeline); both surfaces show persistent copyable reasons
(Cutroom status line selectable + title; Beats panel error lines). No test
triggers Mosaic/Publish.
Contract change surfaced: 287 opt-in tests updated (explicit False = off,
absent = on with group persist, stored-design skip); 287 hook docstring
updated. Suites: deepDive ddma 729 pass + 5 fail (4 are 253-golden 264/286/
289/291-derivation failing identically with my changes stashed — caused by
the user's uncommitted in-flight 253-8 publish (plan flags clip 8 +
untracked mp4); NOT re-goldened, left for the manual next-clip check; plus 1
known 223 failing clean HEAD), ingest 110 pass + 7 fail (5 same environmental
253-goldens proven identical stashed + 2 known streamline failing clean
HEAD), smoke 17/17 PASS. mdIngest: new/updated tests pass (22+2 skips, no
plans — correct), ddma 710 pass + same known 223, ingest 95 pass + same 2,
smoke 17/17 PASS. check_fanout.py: all pairs in sync. Residue untouched (all
pre-existing incl. the 253-8 work). Req 7 manual next clip left to the user.
Guardrails held: no Mosaic runs, no Publish, no social, no plan/content
edits except the intended flag/group fields via the new endpoints (none
triggered in this job), root plan files uncommitted.
