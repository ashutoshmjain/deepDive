# History lesson for agy — since last agy session Dec 6, 2026
Last agy session shown: Issue 183 P10 Segment Hub Investigation, Dec 6, 357 steps. Since then Muse Code/Windows built Issues 184–207; Issue 208 is current/fallback. Read BUG-TRACKER.md and relevant defect-specs before touching code.

Standing discipline: pull both deepDive+mdIngest first, report heads/residue, never stash/delete residue; fix deepDive, mirror code/tests mdIngest, push all/pull all/verify; specs+created mocks deepDive only; mdIngest code-only; user screenshots reference only in C:\Users\ashut\OneDrive\Pictures\Screenshots (WSL /mnt/c/...), check last three by time/content, never fetch/stage/copy/commit screenshot; append build summary before push; real clips are test, daily cadence matters.

Issues:
184 WSL Mosaic prompt unified-prompt-999: stale local settings bypassed hub vault; vault-first prompt. 185 Mosaic API/agent unconfigured: export bypassed load_settings/vault credentials. 186 Mosaic cut ModuleNotFound typer: bare python, venv interpreter probe. 187 Beats Manim missing: shared resolve_python audit. Landed deepDive bc2e1c1a/mdIngest a89a580; 250-12 closed all six.
188 dirty tracked plan churn blocks pull: OPEN-DEFERRED; viewing dirties plans, backup/restore workaround, never silently clean.
189 rclone bisync prior listings lost: dry-run Drive403 destroyed listings, segment stranded; isolated dry-run workdir, guarded auto-resync/backups. Landed 43d2d144/ef87c4a.
190 Patch slower than Assemble +191 WinError17 cross-drive: Patch now segment swap+stream-copy concat, destination temp+atomic replace. Landed 727792f7/cc11f3e.
192 Cockpit sting text-anchor insertion with word alignment/popover/nudge/drag. Landed 58c61d70/3218e1a; live popover check pending.
193 Cockpit empty ledger: double-brace JS template SyntaxError killed script; fixed+node syntax guard. Landed 2917ff75/8502a11.
194 withdrawn/by-design: outro sting legitimately in Mosaic, no card-audio leak.
195 strip final sting from longform: toggle default ON, trim ~5.5s, 500ms video fade, stream-copy Assemble/Patch. Landed 4e4fed18/3b83e51; Ep250 master 2190.247s, full video published.
196 captions dialog one line: stale cross-project browser state; authoritative hub-first fetch/count/coverage/Save gate. Landed 2e775749/2b3099b.
197 Instagram polling publish: OPEN design/spec; CLI 2207027 finalize race, direct Graph API container poll FINISHED then publish same container, token vault, explicit trigger/progress.
198 pre-compile captions zero+stale textarea: generated preview labeled not saved, authority sole state. Landed 75aae812/3564959.
199 formula renderer rejects \underbrace: OPEN; support labels + catalog preflight, no silent substitution.
200 TOC Manim Kind added. 201 pregenerate short unnumbered titles+progressive reveal. 202 Mosaic segment-title OCR route. 203 Beats TOC HTTP500: titles top-band OCR miss, curator error swallowed, Tesseract encoding. Landed c7f943a3/ed5a0cb.
204 TOC keyword map/drop OCR: transcript 1–3gram memory words, reveal when spoken, final hold, manual override, Mosaic SEGMENT TITLES prompt kept for shared clips. Landed 6f254433/e965777; user called keyword map perfect.
205 acoustic word-end before music/final speech: 252-2 flaws→flaw, shared resolver/preview exact stop. Landed 7b9105c3/4e55a30. Important: user later ruled acoustic resolver backwards as word-boundary authority in Issue 208.
206 Beats host strip match vertical baseline/connectors/white mic. Landed dd923d07/9545e56, but mic became ball/golf tee/no blink.
207 exact vertical Yeti mic+blink restored. Landed 0169cfab/35a77ab; user perfect. Do not touch host strip.
208 current: 252-4 selected “When…” but mux starts unselected “It is. When…”; user approved/published clip, fix forward. Precision clipping is Cutroom aspiration. Terminology/order Intro→audio→Bluesy/Howling→audio→Deep Dive Conclusions→Outro; middle four=mux video, all six=Clip. At locked Draft/mux prep rerun Whisper on padded mux speech segments, sequence-align to selected captions, precision bounds from first/last selected words, guard words excluded; mhWaveEdit C→Python closest silence/zero-crossing only inside inter-word gap; acoustic resolver retired; ambiguous alignment visible failure. Full worked mux example in Issue 208 spec.

Product principles: DeepDive pipeline outputs matter; segments ground zero; hub-first/settings vault; Research tab is mdbook; Manim sustained artifact, TOC exception; progress % on initiating button, async/reattachable; speech no fades, music fade-out only, sting duration segment-defined; Instagram CLI only until 197; verify YouTube handle/footer; continue other platforms on failure.

## Specs to refer to
In deepDive `defect-specs/` (repo-saved copies may use `deepdive-spec-*` instead of prompt filename):
- Issues 184–187: `deepdive-prompt-issue-184-wsl-mosaic-prompt-restore.md`
- Issue 189: `deepdive-prompt-issue-189-rclone-bisync-recovery.md`
- Issues 190–191: `deepdive-prompt-issues-190-191-patch-segment-concat-cross-drive.md`
- Issue 192: `deepdive-prompt-issue-192-cockpit-sting-text-anchor.md`
- Issue 193: `deepdive-prompt-issue-193-cockpit-syntax-3545.md`
- Issue 195: `deepdive-prompt-issue-195-longform-remove-final-sting.md`
- Issue 196: `deepdive-prompt-issue-196-cutroom-captions-dialog-one-line.md`
- Issue 197: `deepdive-prompt-issue-197-instagram-polling-publish.md`
- Issue 198: `deepdive-prompt-issue-198-precompile-captions-zero-stale-textarea.md`
- Issue 199: `deepdive-prompt-issue-199-formula-underbrace-renderer.md`
- Issue 200: `deepdive-prompt-issue-200-manim-toc-kind.md`
- Issue 201: `deepdive-prompt-issue-201-toc-pregenerate-progressive.md`
- Issue 202: `deepdive-prompt-issue-202-toc-semantic-whole-clip.md`
- Issue 203: `deepdive-prompt-issue-203-beats-toc-design-500-ep253.md`
- Issue 204: `deepdive-prompt-issue-204-toc-keyword-map-drop-ocr.md` (supersedes `deepdive-prompt-issue-204-toc-reveal-stage-quantization.md`)
- Issue 205: `deepdive-prompt-issue-205-acoustic-word-end-boundaries.md`
- Issue 206: `deepdive-prompt-issue-206-beats-host-strip-match-vertical.md`
- Issue 207: `deepdive-prompt-issue-207-host-strip-yeti-mic-blink.md`
- Issue 208: `deepdive-prompt-issue-208-acoustic-start-prior-words.md`

## Update 2026-12-17 Windows Antigravity
Windows deepDive stale Issue208 residue blocked pull; mdIngest clean pulled ef74a43, tests ran there: ingest71/1/6, ddma406/16/6+2 collection, smoke14/17. Tuple NameError, Windows portability failures Issue253. Residue archived C:\Users\ashut\backups\deepDive-residue-2026-12-17_1008, deepDive clean c562f8b4. Windows deepDive disposable mirror; WSL/hub/GitHub truth. Rerun full tests both repos after pull.
