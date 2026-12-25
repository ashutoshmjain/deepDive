# Issue 284 — Vertical player stage 253 onward

## Evidence
- Screenshot 2026-12-25 08:28 PT deepdive 253: square stage squishes vertical video, black side bars, short left index.
- User: vertical default, longer left index.

## Requirements
1. >=253 vertical clips: 9:16 stage, no squish/pillarbox.
2. Left index taller/full clip list beside vertical stage.
3. Horizontal fallback clips keep 16:9/square stage sensibly, layout switches per clip format.
4. Mobile stacks index above/below, no overflow.
5. Tests layout/format, suites+smoke both, mirror, residue, Build Summary.
6. Manual 253-3 vertical full height, 253-4 fallback sane.

## Out of scope
- Pre-253, social.
