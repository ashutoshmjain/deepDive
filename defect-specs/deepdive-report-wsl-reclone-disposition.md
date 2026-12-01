# Report: WSL re-clone untracked-file disposition (verified 2026-12-01)

Report-only job — no commits, pushes, pulls, ignores, moves, deletes, renames, or code changes were made. Every claim below cites the command, file, or `git` result it was checked against. Where the job brief's "Current state" snapshot differs from what was measured, the measured value wins (marked CORRECTION).

**Missing-spec note (standing instruction 1):** the spec file `defect-specs/deepdive-spec-wsl-reclone-untracked-disposition.md` was NOT found anywhere reachable — not in the workspace root, not under `C:\Users\ashut` (depth-4 search), not in the repo's `defect-specs/` (58 `.md` files, none matching `*wsl*`). So there was nothing to copy into the repo, and the spec-vs-repo cross-check was done against the job brief text itself instead. If the spec exists elsewhere, point at it and this report can be re-checked against it.

**Heads (verified `git log --oneline -1`):** deepDive `5518a9f4` "publish: episode 252 via md² cockpit"; mdIngest `619d9b3` (unchanged — content publishes don't move it). `git status` in both clones matches the brief exactly (7 modified + 24 untracked in deepDive; 1 untracked in mdIngest) — no drift since the 10:38 snapshot.

## §1. Verification of the current state

### §1a. Status — confirmed as briefed (commands above).

CORRECTION to the brief's "What changed since the morning": the 252 publish commit `5518a9f4` (`git show --stat`) contains only `src/252.md`, `src/SUMMARY.md`, the 245/246 transcriptions, and the 250 `cover.webp` — it does NOT contain the 250 site plan change. That change (`infographic_scenes` for clip 7 + `published_url` churn) is the current working-tree modification, made by the 250-7 Manim run at ~09:48, after the 09:23 publish.

### §1b. `.gitignore` — neither repo ignores `ddma/scratch/`
- deepDive `.gitignore` (73 lines, read in full): ignores `book/`, `.gemini/`, build dirs, **`ddma/clips/`** (line 14), `ddma/docs/episodes/` with `!src/ddma/docs/episodes/**` re-include, audio (`*.mp3/*.wav/*.m4a/*.ogg/*.aac/*.flac`, `**/audio/`, `**/transcripts/`, `**/narrative.md`, `**/transcript.txt`, `**/podcast_edit.json`, `**/audio.*`), `ingest/scratch/`, root `/scratch/`, pycache, settings, `ddma/fonts/`. There is NO `ddma/scratch/` entry — the gap from 2026-11-28 is still open, which is why 15 scratch items show as untracked.
- mdIngest `.gitignore` (35 lines): ignores `*.mp4` globally (all video), audio likewise, `ddma/cache/`, `ddma/personal_beats/`. Also no `ddma/scratch/` entry.
- Consequence for fanout: `scripts/check_fanout.py::mirror_tree_files` walks the mdIngest tree with hardcoded `SKIP_DIRS`/`SKIP_FILES` only (lines 25–34, read) — it does NOT read `.gitignore`. So adding `ddma/scratch/` to `.gitignore` will NOT clear the current FAIL; only deleting or syncing mdIngest's stale copy does (§6, item 4).

### §1c. The 7 storyboards — all valid stored Manim designs
Opened and parsed all 7 (`ddma/projects/episode_250/storyboards/clip_{0,2,3,4,5,6,7}_storyboard.json`): every file has keys `[_rule_engine, clip_num, clip_title, design, scenes, stages, total_duration]`, 6 stages each, sizes 7.4–9.9 KB — byte-for-byte the same structure as the tracked `clip_1_storyboard.json`. Kinds: 0 anchor, 2–3 formula, 4 links, 5–7 diagram. None empty, none corrupt. Precedent: 22 storyboard JSONs already tracked in the repo (21 for episode 249, per `git ls-files 'ddma/projects/*/storyboards/*.json'`) — storyboards ARE committed episode data.

### §1d. The two new 252 directories
`ddma/projects/episode_252/` (5 files): `252.m4a` 38 MB (audio render — ALREADY IGNORED via `*.m4a`, verified `git check-ignore`), `plan.json` 74 KB (commit candidate), `project_info.json` 201 B (commit candidate — 251 precedent `45ff14ba` committed exactly `plan.json + project_info.json + transcription.json`), `transcript.txt` (ALREADY IGNORED via `**/transcript.txt`), `transcription.json` 2.4 MB (commit candidate).
`src/ddma/docs/episodes/252/` (7 entries): `clips/` EMPTY (nothing to commit yet — first publish will fill it), `252.m4a` ignored, `narrative.md` ignored (`**/narrative.md`), `podcast_252.mp3` 77 MB ignored (`*.mp3`), `podcast_edit.json` ignored, `transcript.txt` ignored, `transcription.json` 2.4 MB (commit candidate). Per-file status verified with `git check-ignore -v` (each ignored file names its rule).

### §1e. The 7 modified files — what changed
- `ddma/plan.json` + `ddma/docs/plan.json` (~60–64k-line diffs): the working copies now hold episode 250's plan (titles/run_ids/`published`/`infographic_scenes` for 250) where HEAD holds 248's ("What Exactly Is Reality?"). Root cause verified in code: `save_plan()` in `ddma/scratch/run_curator.py:487` writes the root `plan.json` on EVERY save, and lines 488–495 side-sync the episode plan into `docs/` and `../src/ddma/docs/`. These regenerate on load/save — LEAVE LOCAL, do not commit.
- `ddma/projects/episode_247/plan.json`: coherent continued-247 work, not corruption — caption re-sync (`caption_chunks`/`_caption_words` + sigs) across all 24 clips, plus targeted clip 16–19 edits (titles, `bridge_text`, `locked`, `visual_source`) and `audio_duration`/`_compiled_sig` updates (verified by diffing HEAD version clip-by-clip; last commit `4f819512` Batch 3). COMMIT — but spot-check the 16–19 title changes first (§6).
- `ddma/projects/episode_250/plan.json`: added `infographic_scenes` (Manim design state, e.g. clip 0) — COMMIT.
- `ddma/projects/episode_250/plan.meta.json`: `updated_at` 11-27 → 12-01 timestamp only — COMMIT alongside the plan (written by the same `save_plan`, line 485).
- `.../storyboards/clip_1_storyboard.json`: the user's deliberate re-design — kind anchor→diagram, directive "forced anchor" → "kind-forced: diagram; diagram-picked: groundzero" — COMMIT.
- `src/ddma/docs/episodes/250/plan.json`: clip-7 `infographic_scenes` (250-7 Manim run 09:48, kinds title/diagram) + `published_url` line churn — COMMIT. (This is the pending half of the 250-7 publish; the mp4 `250-7.mp4` itself is already tracked per `git ls-files`.)

### §1f. The 15 `ddma/scratch/` items (sizes via Get-ChildItem)
| Item | What (sampled contents) | Reproducible / needed? |
|---|---|---|
| `249-master/` (81 files, 103 MB) | Trial POC `assemble249.py` + `.ass` caption files | Superseded by in-app H2 assembler; regenerable |
| `249-merge/` (1 file, 315 B) | `vf_1.txt` filter fragment | Trivially regenerable |
| `249-patch/` (17 files, 356 MB) | `.ass` caps + `head_1.mp4` patch intermediates | Regenerable via Patch |
| `249-reassemble/` (69 files, 411 MB) | Two ~100 MB master variants (`-stale`, `-splice`) + caps | Superseded trial outputs |
| `249-v1/` (3 files, 12 MB) | Test segment + caps + vf | Superseded trial outputs |
| `249-v2/` (64 files, 131 MB) | Caption set from the v6 trial | Superseded trial outputs |
| `250-merge/` (8 files, 2 KB) | `vf_0..7.txt` merge filter scripts | Regenerable via merge |
| `assemble_v2_249.py` (4.5 KB) | One-shot V2 full re-assembly docstring: "local-only … Guards: every input is 249-pinned" | One-shot, superseded by `_h2_patch_clip_249`/assemble |
| `ep249_equations_v2.json` (2.0 KB) | Catalog w/ `tex` field | Derived (TeX from `src/249.md` + plan norms) |
| `ep250_equations_v2.json` (2.0 KB) | Same shape for 250 | Derived |
| `probe249/` (3 files, 135 KB) | Manim/Mosaic probe frames + baseline hashes | Diagnostic leftovers |
| `quarantine249/` (2 files, 97 KB) | `249-7-broken.mp4` + `249-7-Unlocked_Clip.mp3` (17 KB) | Quarantined bad outputs; mp3 may be the only copy of that audio snippet (§6) |
| `rerender_tex_249.py` (4.1 KB) | One-shot V2 re-render: "No design call, no board/plan write" | One-shot, superseded by Patch/re-merge |
| `server_logs/` (4 files, 70 KB) | `beats_8001`/`curator_8000` .log/.err.log | Rotatable logs |
| `thread_tex_249.py` (2.7 KB) | One-shot TeX threading: "maps via `match_tex_for_norm`, stores verbatim TeX" | One-shot, job done (boards carry `equation_tex`) |
| **The three scripts — runtime check** | Searched `deepDive/ddma`, `deepDive/ingest`, `deepDive/scripts` for `assemble_v2_249|rerender_tex_249|thread_tex_249|ep249_equations_v2|ep250_equations_v2` | **0 hits** — nothing imports, invokes, or searches for them. Per the runtime-dependency principle they are scratch, not source. The equations JSONs are likewise unreferenced and derived. |

### §1g. mdIngest untracked file + fanout
- `mdIngest/ddma/scratch/ep249_equations_v2.json` (1,511 B) is the OLDER v1: no `tex` field, mojibake bytes (fails UTF-8 decode at 0x81), vs deepDive's 2,020 B v2. Neither copy is referenced by any code.
- `scripts/check_fanout.py` run just now: same single FAIL (`ddma\scratch\ep249_equations_v2.json — blob mismatch; 1 pair(s) out of sync`). Gitignoring `ddma/scratch/` will NOT resolve it (no `.gitignore` awareness, verified above) — only deleting or syncing mdIngest's copy does.

## §2. Disposition table (current untracked/modified files)

| File/group | Disposition | Why (evidence + WSL criterion) | Risk if wrong |
|---|---|---|---|
| 7× `episode_250` storyboards (0,2–7) | COMMIT | Valid designs (§1c); 22 boards already tracked; a fresh WSL clone needs them to render/merge without re-running design | Low — matches tracked kind exactly |
| `episode_252/{plan.json, project_info.json, transcription.json}` | COMMIT | 251 precedent (`45ff14ba`); WSL needs project state to work the episode | Low — pure episode data |
| `src/.../252/transcription.json` | COMMIT | Same precedent (251 committed the site transcription) | Low |
| `episode_252/252.m4a`, both `transcript.txt`, `narrative.md`, `podcast_252.mp3`, `podcast_edit.json` | LEAVE (already ignored) | Verified ignored per-file (§1d); audio/transcripts live in dd_hub; WSL gets them via rclone, not git | None — no action |
| `src/.../252/clips/` (empty) | NOTHING (empty dir; git won't track it) | Fills on first 252 publish via carousel sync | None |
| All 15 `ddma/scratch/` items | GITIGNORE (incl. the 3 scripts + 2 JSONs) | 0 runtime references (§1f); ~900 MB trial outputs; WSL never needs them | Low — reversible; DELETE variant in §6 |
| `episode_247/plan.json` | COMMIT (after 16–19 title spot-check) | Coherent caption-sync + targeted edits (§1e), not corruption | Medium — committing a stale overwrite would snapshot wrong titles; the spot-check costs minutes |
| `episode_250/plan.json` + `plan.meta.json` | COMMIT (together) | Manim state for clips 0–7 + rev timestamp; canonical backup for WSL | Low |
| `episode_250` clip_1 storyboard | COMMIT | User's deliberate re-design (§1e) | Low |
| `src/.../250/plan.json` | COMMIT | Clip-7 Manim state = pending half of 250-7 publish (§1e + CORRECTION) | Low |
| Root `ddma/plan.json` + `ddma/docs/plan.json` | LEAVE LOCAL | Regenerated on every save (`save_plan:487`); committing snapshots whichever episode was loaded last | Medium — committing would fake a canonical plan that the next save overwrites |
| mdIngest `ep249_equations_v2.json` | DELETE (user's call, §6) | Older, mojibake, unreferenced; gitignore does NOT fix the fanout FAIL | Low — only copy is stale; deepDive v2 stays (gitignored) |
| 47 tracked `ddma/scratch/*` files (pre-existing) | NOTHING | `.gitignore` affects untracked files only — verified 47 tracked (`git ls-files`) stay tracked regardless | None — no action, noted for §4 |

## §3. File-kind policy (verified against the actual repos)

| File kind | Where it lives | Destination | Why (verified) |
|---|---|---|---|
| Code (`ddma/*.py`, `ingest/*`, `scripts/*`) | Repo, tracked | GitHub | The product; WSL clones it. Mirror rule: mdIngest gets code only |
| Specs (`defect-specs/*.md`, incl. this report) | deepDive only, tracked | GitHub | Record of record; mdIngest is code-only, no specs |
| Mocks (`defect-specs/mocks/*`) | deepDive only, tracked | GitHub | Same as specs |
| Tests (`ddma/tests/*`, `ingest/tests/*`) | Repo, tracked | GitHub | Run on both clones |
| Episode markdown (`src/*.md`, 134 tracked) | Repo, tracked | GitHub | mdbook source; WSL builds/serves from git |
| Episode site folders (`src/ddma/docs/episodes/<ep>/`) | Repo, partially tracked | GitHub (selective) | `transcription.json`, covers, clip mp4s tracked (verified 250 clips 0–7); audio/narrative/edit-jsons ignored by rule |
| Mosaic clip mp4s (website media) | `src/.../clips/*.mp4`, tracked (250: 0–7) | GitHub | Verified `git ls-files`; the site's media |
| Manim mp4s + infographics (`250-N-manim.mp4`, `*-infographic.mp4`) | `ddma/clips/`, ALL IGNORED (0 tracked; `check-ignore` hits) | Stays untracked | Regenerable via design/render; `ddma/clips/` ignored wholesale |
| Merged segments (`*-segment.mp4`) | `ddma/clips/`, ignored | Stays untracked | Regenerable via merge; verified ignored |
| Longform masters | Local + dd_hub (`video/podcast_<ep>.mp4`) | dd_hub (+ local slot) | Assembler writes hub master slot (verified `assemble_episode_master_from_segments` hub copy); never committed |
| Podcast audio (`.mp3`, `.m4a`) | dd_hub/audio + episode dirs; 0 audio files tracked (`git ls-files` audio grep: empty) | dd_hub | 77 MB `podcast_252.mp3` already ignored in-repo |
| Mosaic run artifacts (run-ID files) | dd_hub `episodes/<ep>/` | dd_hub | Hub-first (`working_asset_hub_path`, run_curator.py:499); local `clips/` is a cache |
| Transcriptions (`transcription.json`) | Repo per-episode, tracked (245–250 verified) | GitHub | 251/252 precedent; WSL needs them for render/publish |
| Covers (`cover.webp`) | Repo site folders, tracked (244–247 verified) | GitHub | Website asset; 252 publish committed 250's |
| Frame assets (`chrome_*.png`, `strip_*.mp4`) | `ddma/assets/`, tracked (249+250 verified) | GitHub | Build inputs baked into segments; episodes share them |
| Project files (`project_info.json`, `mosaic_jobs.json`…) | Mixed: `project_info.json` tracked; `mosaic_jobs.json` + `ingestion_progress.json` IGNORED (gitignore lines 52–53) | GitHub / stays untracked | Job state regenerates; project identity commits |
| Storyboards (`storyboards/*.json`) | Repo, tracked (22 verified) | GitHub | Stored Manim designs; WSL needs them to render without Gemini |
| Episode plans (`projects/episode_<ep>/plan.json`) | Repo, tracked (local cache) + dd_hub canonical with `plan_rev` | GitHub (backup) + dd_hub (canonical) | `save_plan` writes hub FIRST then local (run_curator.py:481–484); hub unreachable = save refused. WSL reads hub live via rclone AND git as backup |
| Root plan files (`ddma/plan.json`, `ddma/docs/plan.json`) | Working copies | Stays untracked (leave local) | Overwritten on every save/load (`save_plan:487`); committing them snapshots transient state |
| dd_hub contents | `G:\My Drive\dd_hub` (not a git repo — no `.git` at root, verified) | dd_hub | Separate store, rclone-synced to WSL; never committed |
| `ddma/scratch/*` (untracked 15) | Local trial outputs | Stays untracked (gitignore) | §1f; ~900 MB, 0 references, all reproducible or spent |
| mdIngest scope | Code + tests mirror only | GitHub | No specs/mocks/plans/site media (verified: no `assets/`, no episode plans in mdIngest tree) |

Policy-vs-repo mismatches found: (1) the brief's "Current state" says the 252 publish committed the 250 site plan change — it did not (CORRECTION in §1a; that change is pending in §2). (2) The brief implies the fanout FAIL is fixed by gitignoring — it is not (verified no `.gitignore` awareness). No other mismatches: every other policy line checks out against `git ls-files` / `check-ignore` / code reads.

## §4. The exact `.gitignore` change

Add one line to deepDive `.gitignore` (e.g. under the ingest-scratch block, line 43–48 area) and one line to mdIngest `.gitignore` (e.g. near `ddma/cache/`):

```
ddma/scratch/
```

Trailing slash = directory-only match. Effect verified safe: `.gitignore` never affects tracked files, and deepDive has 47 tracked files under `ddma/scratch/` (utility scripts incl. the Cutroom server `run_curator.py`; `git ls-files` counted) and mdIngest has 6 — all stay tracked and committable after the change. The 15 deepDive-untracked items and the 1 mdIngest-untracked item stop showing in `git status`. No currently-tracked file changes state (verified: the only modified scratch file in either repo is none — `git status` shows no `M ddma/scratch/*`).

## §5. Commit grouping (proposed, NOT executed)

Three commits, oldest episode first (each independently reviewable; each pushes Hub-state + its metadata together):

1. `commit 247 plan: caption re-sync + clips 16-19 editorial` — `ddma/projects/episode_247/plan.json` (after the §6 spot-check).
2. `commit 250 Manim state: clips 0-7 designs + clip-1 re-design + site plan` — `ddma/projects/episode_250/plan.json`, `plan.meta.json`, `storyboards/clip_{0,1,2,3,4,5,6,7}_storyboard.json` (7 untracked + 1 modified), `src/ddma/docs/episodes/250/plan.json`.
3. `commit 252 episode data: plan + transcription` — `ddma/projects/episode_252/{plan.json, project_info.json, transcription.json}`, `src/ddma/docs/episodes/252/transcription.json`.
Alternative (if the user prefers one review unit): a single `commit episode data: 247 plan, 250 Manim state, 252 project` — acceptable since all three are the same kind (episode data), but the three-commit split bisects cleanly by episode if 247 needs a revert.

## §6. Needs the user's call

1. **Spec file missing** — `deepdive-spec-wsl-reclone-untracked-disposition.md` was not found anywhere reachable (workspace root, home-tree depth-4 search, repo `defect-specs/`). The policy cross-check used the brief text. Cost of skipping: this report may misstate the spec's policy table. If the file turns up, say where — re-check is cheap.
2. **247 clip 16–19 titles** — verify the new titles/bridge-text are the intended editorial (read the diff hunks for clips 16–19, ~minutes) before committing; committing blind snapshots them as canonical. Everything else in the 247 diff is mechanical caption sync.
3. **Scratch: GITIGNORE (keep ~900 MB) or DELETE (reclaim)?** Recommendation is GITIGNORE (reversible, zero risk). DELETE reclaims ~900 MB (249-patch 356 MB + 249-reassemble 411 MB dominate) but is irreversible for the two master variants and quarantine files — nothing references them, but a human glance at `249-reassemble/*-stale/splice` and `quarantine249/` before deleting costs minutes and removes all doubt.
4. **mdIngest stale equations copy: DELETE the file** (my recommendation — resolves the fanout FAIL; the deepDive v2 stays, gitignored) **or SYNC deepDive's v2 over it** (keeps a useless-but-synced file in both clones). Note: with `ddma/scratch/` gitignored in both repos, either action leaves no trace in `git status`.
5. **Quarantine mp3** — `quarantine249/249-7-Unlocked_Clip.mp3` (17 KB) may be the only copy of that audio snippet. If 249-7's audio already exists in dd_hub, it is pure trash; if not, say where it should live before any DELETE.
6. **Cosmetic** — the root-plan diffs also carry 250-0 `published`/`published_url` churn from normal publish flow; harmless, and the files stay uncommitted anyway.
7. **Code note (not a defect, not fixed)** — `save_plan` writes the root `plan.json` with CWD-relative path (`run_curator.py:487`) and side-syncs site plans whenever the directories exist (lines 488–495). That is the mechanism behind both the root-plan churn and the auto-synced site plans. Flagging only because it explains the working tree, per the brief's guardrails.

## §7. WSL verification checklist (run after the disposition executes + pushes)

- [ ] `git pull` both clones on WSL (deepDive + mdIngest); `git log --oneline -1` matches the pushed heads.
- [ ] `git status --short` clean in both clones except the two root plan files (which regenerate on first load/save).
- [ ] `ls ddma/projects/episode_250/storyboards/clip_{0,1,2,3,4,5,6,7}_storyboard.json` — all 8 present; each parses as JSON with `design` + 6 stages.
- [ ] `ls ddma/projects/episode_252/{plan.json,project_info.json,transcription.json}` + `src/ddma/docs/episodes/252/transcription.json` present.
- [ ] `ddma/projects/episode_250/plan.json` contains `infographic_scenes` for clips 0–7; `episode_247/plan.json` has 24 clips with `caption_chunks`.
- [ ] `python scripts/check_fanout.py` → `All pairs in sync` (after §6 item 4).
- [ ] `git status` shows no `ddma/scratch/` entries (gitignore active) in either clone.
- [ ] rclone dd_hub mount live on WSL: hub `episodes/250/plan.json` + run-ID files present; `podcast_252.mp3` in hub audio.
- [ ] Smoke: load episode 250 in Cutroom on WSL (root plan regenerates), open Beats Studio storyboard for clip 7 (design present, no re-design needed), confirm 250-7 site mp4 plays from the repo copy.
- [ ] No file the WSL side needs is missing — anything absent goes back to §6 rather than being worked around.


## Execution summary (executed 2026-12-01, Windows)

Step 0 — report file: no staging file at `C:\Users\ashut\OneDrive\Desktop\github\deepdive-report-wsl-reclone-disposition.md`, so nothing was copied. The repo already held the report (`defect-specs/deepdive-report-wsl-reclone-disposition.md`, untracked, 20,980 B, verified content) from the report job.

Step 1 — 247 spot-check: PASS. Clips 16–19 are coherent Cutroom editorial, not corruption: clip 16 gained `audio_duration` 126.6 + `visual_source` mosaic; clips 17–19 retitled within the chess/AI-regulation thread (e.g. 19: "Uh, Yeah, I See the Chess Board Now" → "Exclusion by Regulation"), `locked` False→True, `visual_source` infographic, `audio_duration` filled; old bridges were placeholders ("What is the deeper secret behind Part NN?"). No nulls, no truncation, no wrong-episode data. Proceeded to Commit 1.

Step 2 — `.gitignore`: added exactly one line (`ddma/scratch/`) to deepDive `.gitignore` (under the ingest-scratch block) and mdIngest `.gitignore` (near `ddma/cache/`). Verified after: no `M ddma/scratch/*` anywhere (47 tracked deepDive + 6 tracked mdIngest scratch files unaffected), all 15 deepDive scratch items gone from `git status`.

Step 3 — Commit 1 (`de14affd`): `commit 247 plan: caption re-sync + clips 16-19 editorial` — `.gitignore` + `ddma/projects/episode_247/plan.json` (2 files).

Step 4 — Commit 2 (`1ee7fa99`): `commit 250 Manim state: clips 0-7 designs + clip-1 re-design + site plan` — 250 plan + plan.meta + 8 storyboards (7 new + clip_1 modified) + site 250 plan + this report file (12 files).

Step 5 — Commit 3 (`commit 252 episode data: plan + transcription`, heads the pushed range): `commit 252 episode data: plan + transcription` — exactly the 4 verified files (150,919 insertions, all transcription JSON). The 252 audio/`transcript.txt`/`narrative.md`/`podcast_edit.json` were never staged (verified via `git check-ignore`).

Step 6 — mdIngest: deleted untracked `ddma/scratch/ep249_equations_v2.json` (older v1, no `tex`, mojibake — no staging needed for an untracked delete). Committed `.gitignore` as `a9da6ed` (`gitignore ddma/scratch; drop stale equations copy (fanout FAIL)`). mdIngest tree clean afterward.

Push: deepDive `5518a9f4` through the 252 commit above → master OK; mdIngest `619d9b3..a9da6ed` → master OK. Pulled both after: already up to date at the new heads.

Step 8 verification (Windows): deepDive `git status` clean except `M ddma/plan.json` + `M ddma/docs/plan.json` (regenerate on load/save, left local by design) — no scratch entries. mdIngest `git status` clean. `scripts/check_fanout.py` → `All pairs in sync` (the FAIL resolved by the Step 6 delete). New heads: deepDive 252 commit (final SHA in the push reply), mdIngest `a9da6ed`; all three/four commits confirmed on the remotes. WSL verification is the user's job (not done here, per instructions).
