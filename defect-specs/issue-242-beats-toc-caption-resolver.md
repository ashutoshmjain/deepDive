# Issue 242 Beats TOC caption resolver
2026-12-15 20:59 PST Episode 252 P4 after Issue 241.
Error: Design failed (1): Part 4: TOC keyword map needs timestamped transcript words and this clip has none - transcribe/caption this clip first, or type short outline titles...
Issue 241 restored/resolved caption words for design/strip, but TOC keyword map path still reads empty literal words. Wire TOC through resolve_clip_caption_words, same provenance, no Whisper/recut. Audit all Beats caption consumers.
Accept P4 design starts without manual TOC, P5/P6 unaffected, smoke pass.
