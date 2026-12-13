# Issue 222 — SEV1 CAPTIONS^3 after Draft excision + Mosaic

## Standing
Pull both, report heads/residue, never stash/delete. Spec deepDive only, summary before push, mirror code/tests, push/pull both, full smoke. Hub-first. Screenshot original check last three in `C:\Users\ashut\OneDrive\Pictures\Screenshots` around 2026-12-12 19:27 PST; reference only, never copy/commit.

## User report
Removed “clip 6” in Draft (likes UI), Accept mux, started Mosaic. Green Mosaic button shows captioned mux embedded in another; second try embeds another. Three captions: CAPTIONS^3. Screenshot 0:02/2:48, tiny nested “Palisades Shut Down”, outer caption “clip six. the palisades shut down”, footer Mosaic/deepDive podcast.

## Diagnose before fix
Trace artifact provenance end-to-end for affected clip (identify from hub/plan/logs; do not assume episode):
1. Draft Accept output path/name/fingerprint.
2. Mosaic export input path/name: must be clean mux/body intended for Mosaic, never prior captioned master/Mosaic output.
3. Mosaic run output path/name/run_id.
4. Final packaging input: Mosaic artifact + cards/captions/footer exactly once.
5. Green Mosaic button playback source.
6. Repeat click/retry behavior: idempotent, no nesting, no duplicate paid run without explicit confirmation.
Likely recursive input selection/heal/cache aliasing after excision changed fingerprint/duration. Prove with paths/hashes/durations/frame checks; do not mask by rerender/manual delete.

## Fix invariants
- Artifact types distinct and enforced: source segments → clean mux → Mosaic artifact → captioned master. A captioned master/Mosaic output can never become Mosaic input or packaging body.
- Hub-first canonical slots + provenance/fingerprint; local cache derived. Stale/mismatched artifact fails visibly, never silently wraps.
- Draft excision invalidates downstream Mosaic/master exactly once; Accept rebuilds clean mux/captions from segments+excisions.
- Mosaic retry/resume idempotent; green button plays latest valid Mosaic/master, state visible.
- Caption/host/footer layers applied exactly once; automated frame/dimension/footer checks detect nested mux.

## Acceptance
1. Reproduce affected clip state in disposable hub/copy without paid Mosaic; prove recursion path.
2. After fix, Draft remove → Accept → Mosaic preflight shows clean input provenance; no paid run in tests.
3. Simulated Mosaic artifact packaging yields one caption layer, one host strip, one footer.
4. Repeat Mosaic click/retry cannot nest or duplicate layers.
5. Existing valid clips unaffected; full smoke PASS; verify 5/5; residue explicit.
Executor agy WSL. SEV1: stop further Mosaic attempts on affected clip until input provenance proven.

## Caption semantics — user, 2026-12-12 19:30 PST
UI is exactly wanted. Test removed two words (“clip 6”); normally only small sounds. Scrubbed audio must also leave captions: caption words/chunks overlapping excision removed or trimmed, downstream timings shifted. If excision removes whole word(s), those words must not appear in captions. Draft remains narrow transition-sound scalpel; transcript pane remains word/segment editing, but Draft must not produce audio/caption mismatch.

## Root-cause evidence from current remote code — Brownie, 2026-12-12
- UI green/active can derive from `mosaic_state === completed` even without run_id (`curator.html` hasMosaicRender/isMosaicActive).
- Server `_clip_ground_truth_complete()` returns completed if published OR run file OR `-original.mp4` OR hub/local generic `{ep}-{num}.mp4` exists. Draft Accept creates generic captioned mux/master, so status can falsely become Mosaic completed/green with no mosaic_run_id.
- Compile body candidates: run-id Mosaic file, then `-original.mp4`, `-mosaic.mp4`; if none, fallback generic `{ep}-{num}.mp4` (captioned mux/master) and package captions/host/footer again → nesting. Repeat compounds.
Fix must separate Draft mux existence from Mosaic completion; green only valid current run_id + matching Mosaic artifact/fingerprint. Missing run artifact must fail visibly, never fallback generic captioned master as Mosaic body.


---

## Diagnosis & Build Summary (2026-12-12, agy WSL)

### 1. Forensic Root Cause (Episode 252, Clip 6 — `"Palisade's Shut Down"`)
- **Screenshot evidence (reference only)**: `Screenshot 2026-12-12 192346.png` (`2026-12-12 19:23:46 PST`) shows a `0:02/2:48` `1080x1920` packaged video with outer host strip (`SATOSHA | mic | SATOSHI`), outer caption `"clip six. the palisades shut down"`, outer footer `Mosaic | deepDive podcast`, and a tiny nested packaged video (`"Palisade's Shut Down"`) inside the center 740×740 box.
- **Provenance trace on hub + local**:
  - `dd_hub/episodes/252/plan.json` clip 6 had `mosaic_run_id: "96499f88-73f6-4852-8cb4-5706f2a9a259"` and **no** `252-6-mosaic-96499f88-*.mp4` anywhere on hub or local (unlike clips 0–5 which all had `1080x1080` `252-<N>-mosaic-<run_id>.mp4`).
  - `dd_hub/episodes/252/mosaic_jobs.json` clip 6 showed `status: "completed", progress: 100` with `last_update - start_time = 0.0007s` (reconciled falsely in <1ms).
  - `ddma/clips/252-6-mosaic.mp4`, `ddma/clips/252-6.mp4`, `dd_hub/episodes/252/252-6.mp4`, and `src/ddma/docs/episodes/252/clips/252-6.mp4` were all byte-identical (`5188617B`, `168.84s`, `1080x1920`, `sha=c0a7b979b359`).
- **Four-part failure chain**:
  1. **Draft Accept polluted Mosaic/Master slots**: `compile_clip --force-draft` wrote its `1080x1920` black-canvas captioned Draft mux to `clips/{ep}-{num}-mosaic.mp4` (`variant_path`) and copied it to `dd_hub/episodes/{ep}/{ep}-{num}.mp4`, `dd_hub/mosaics/{ep}-{num}.mp4`, and `src/ddma/docs/episodes/{ep}/clips/{ep}-{num}.mp4`.
  2. **False green Mosaic status**: `_clip_ground_truth_complete()` treated generic `{ep}-{num}.mp4` as Mosaic completion; `get-project` treated `{ep}-{num}-mosaic.mp4` as `has_mosaic_file = True`; `curator.html` turned the Mosaic button green on `mosaicState === 'completed'` even with no real Mosaic run artifact.
  3. **CAPTIONS^N self-referential recursion**: `ddma.py:compile_clip` listed `clips/{ep}-{num}-mosaic.mp4` inside `mosaic_candidates` — the exact same path it writes its `1080x1920` packaged output to! With no `252-6-mosaic-<run_id>.mp4`, each Mosaic compile read its own previous `1080x1920` packaged output as `backup_path`, scaled it into the 740×740 box, burned another host strip + captions + footer on top, and overwrote `252-6-mosaic.mp4` and `252-6.mp4`.
  4. **Caption excision mismatch**: `extract_clip_words` and `generate_clip_captions` omitted `excisions` from cache signatures (`_audio_sig`, `_caption_sig`) and did not subtract `excisions` from segment word intervals or shift downstream word timings.

### 2. Fixes Implemented (deepDive + mirrored to mdIngest)
- **`ddma/ddma.py`**:
  - Distinct artifact slots enforced:
    - `mux_clip` writes clean `1080x1080` upload body to local derived cache (`{ep}-{num}-mux-body.mp4` via `--out-name`), never overwriting hub `{ep}-{num}.mp4`.
    - `compile_clip --force-draft` writes ONLY local `clips/{ep}-{num}-draft.mp4`, never overwriting `{ep}-{num}-mosaic.mp4`, `dd_hub/mosaics/`, `dd_hub/episodes/{ep}/{ep}-{num}.mp4`, or `src/ddma/docs/`.
    - `compile_clip` non-draft Mosaic resolves raw body **hub-first** ONLY from `{ep}-{num}-mosaic-{mosaic_run_id}.mp4` or legacy `-original.mp4` (removed `{ep}-{num}-mosaic.mp4` and `{ep}-{num}.mp4` fallback completely). Refuses loudly (`exit 1`) if raw Mosaic body is missing.
  - Added `_is_packaged_vertical_master()` guard + `-metadata comment=ddma_packaged_master=1` tag on packaged outputs: refuses loudly if any candidate body is `1080x1920`, tagged `ddma_packaged_master=1`, or named `{ep}-{num}.mp4` / `-mosaic.mp4` / `-draft.mp4`.
  - Caption excision semantics (`_apply_excisions_to_words_by_segment` + `generate_clip_captions`): includes `excisions` in `_audio_sig`/`_caption_sig`/`_compiled_sig`, drops words overlapping excised ranges, trims partial edge words, shifts all downstream words/segments left (including 5ms interior crossfade offset), and prevents stale `clip['text']` from re-inserting excised words.
- **`ddma/scratch/run_curator.py`**:
  - `_clip_ground_truth_complete()` and `_hub_mosaic_evidence_complete()` no longer accept generic `{ep}-{num}.mp4` as Mosaic completion.
  - `get-project` `clip_statuses` requires `-original.mp4` or matching `-mosaic-{run_id}.mp4` for `has_mosaic_file = True` (removed `-mosaic.mp4`).
  - `run_mosaic_pipeline` muxes clean `1080x1080` upload body into `clips/{ep}-{num}-mux-body.mp4`.
  - `_draft_job_snapshot` / `_start_async_draft_compile` serve `/clips/{ep}-{num}-draft.mp4`.
  - `/draft-accept` invalidates stale `mosaic_run_id`, `mosaic_jobs`, `_caption_sig`, `_caption_words_sig`, `_caption_words`, and `caption_chunks` when excisions/edits are saved.
  - `/export-to-mosaic?dry_run=true` reports clean input provenance (`input_kind: "clean_segments_plus_excisions"`, `upload_body_slot`, `excisions_count`, `never_uses_packaged_master: True`).
- **`ddma/curator.html`**:
  - `isMosaicActive`, green Mosaic button rendering, and `hasMosaic` click handler strictly require `Boolean(clip.mosaic_run_id) && Boolean(statusInfo.has_mosaic_file)` (removed stale `mosaicState === 'completed'` bypass).
- **`ddma/tests/test_issue_222_captions_cubed_invariants.py`**:
  - 5 unit + disposable ffmpeg integration tests covering `_is_packaged_vertical_master` guards, caption word removal & downstream timing shift, ground-truth completion separation, Draft isolation + loud refusal on missing raw Mosaic body + idempotent double Mosaic compile without nesting, and `curator.html` JS/guard verification.

### 3. Verification
- Targeted unit tests (`test_issue_222_captions_cubed_invariants.py` + `test_cutroom_published_heal_status.py` + `test_issue_218_*` + `test_issue_219_*`): **17/17 OK**.
- Full browser smoke harness (`python3 scripts/smoke_regression.py`): **PASS (17/17 checks, 0 console/page/HTTP>=400 errors)**.
- Fan-out parity (`scripts/check_fanout.py`): byte-identical across `deepDive` and `mdIngest`.
- Note on live Cutroom server: restart Cutroom (`port 8000`) to pick up the updated `run_curator.py` before retrying Clip 252-6.
