# Issue 243 Clip Audit, Replace Audio, Reseed, Search Highlights
Episode 254, 2026-12-16. Screenshots 06:42/07:15 PST check last three Windows Screenshots reference only. Mock mocks/issue-243-clip-audit.html (center+right panes only; left unchanged).

## Bug 1 — Clip durations discovered too late
Only 2 of 9 seeded clips under 3:00, worst 7:56.8, discovered after ~1h podcast fixing/export. Clip Audit must show count/durations/over-3:00/worst immediately after transcription, before sting/render work.

## Bug 2 — Possible missing Clip cue
User suspects Clip 20 or 21 absent. Audit spoken Clip+number sequence 10–22 individually; report missing/duplicate/out-of-order with timestamp/text. Research markdown has no cues; transcript is authority.

## Bug 3 — Stings placed at generic “clip”
Stings before “in the next clip…” or no clip word; 100% manual. Place only immediately before spoken Clip+number. Generic clip never triggers. Ambiguous/unmatched visible.

## Bug 4 — Replace audio does not reseed Cutroom
Flow: 1 Replace Audio (Archive Old) imports/archives only, no reseed. 2 Transcribe Audio. 3 Clip Audit. 4 Accept Audit + Place Stings + Reseed Cutroom regenerates plan from new cues, invalidates stale artifacts/status.

## Bug 5 — Search progression breaks after cut
Search Clip next-find works, but Cut selected speech breaks progression. Vim-style highlight all occurrences + count; highlights persist through cut/sting/listen/scroll; next/previous resumes; clear only explicit.

## Preserve existing good features
Four-sting chooser; place sting in front of cursor; click sting in transcript to listen flow; cut audio red crossed text; existing panes/style except center/right additions.

## Acceptance
User recasts 254 audio, manual test: replace→transcribe→audit upfront→accept→stings at Clip N→Cutroom reseeded; search highlights persist after cut; old state archived; full smoke pass. Builder appends Build Resolution before commit, mirrors mdIngest, pushes both, reports heads/residue.

## Explicit button states
First upload (no transcribed audio): Replace Audio (Archive Old) greyed out/hidden; Upload enabled, then Transcribe, Clip Audit, Accept/Reseed. Replace enabled only when transcribed audio already exists. No step may reseed before transcription+audit acceptance.
