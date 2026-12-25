# Issue 283 — Web pickup Beats verticals 253 onward

## Evidence
- Live 2026-12-25: deepDive 253 player horizontal 1,2,3,4,6 only, no 0/verticals. Shutri Infographics no 253.
- GitHub has 253-0/1/2/3 vertical + horizontal 1,2,3,4,6.
- User: going forward Beats Studio verticals publishing; 253 onward enforce pickup vertical from Beats publishing GitHub; Cutroom existing fallback.

## Suggestion / Requirements
1. Player source priority per clip >=253: *-vertical.mp4 if published, else Cutroom horizontal *.mp4 fallback, else absent.
2. Include clip 0 when vertical exists. Titles from plan/manifest.
3. deepDive episode page + Shutri Infographics both consume same manifest/player data; add 253+ episodes.
4. Publish vertical/horizontal updates manifest atomically; no manual src edit.
5. Tests priority/fallback/0, suites+smoke both, mirror, residue, Build Summary.
6. Manual 253 page shows 0-3 vertical, 4/6 fallback, Infographics 253.

## Out of scope
- Pre-253 migration, social.
7. Last published vertical only: redesign/re-render (often for horizontal) does NOT auto-pickup; web updates only on explicit Publish vertical, replacing prior published vertical.
