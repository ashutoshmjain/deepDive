# Issue 280 — Draft tail spill + excision unmapped errors

## Evidence
- Screenshot 2026-12-24 18:00 PT P3 Draft Removed 3.76s, errors selection [163.09,164.76] and [163.00,165.09] maps to no speech audio; nothing persisted. Clip 02:47.9.
- User: transcript bound realities, why spill first place; removing extra gives errors.

## Requirements
1. Root-cause trace spill: segment end vs precision end vs sting/outro assembly, why audio beyond realities included.
2. Excision of tail/sting/outro region maps/persists or explicit refusal before Remove, never error after removal state inconsistent.
3. Removed duration/state consistent Accept/Cancel/Undo.
4. Tests P3 tail, suites+smoke both, mirror, residue, Build Summary.
5. Manual P3 clean tail no clip4, no errors.

## Out of scope
- Mosaic/Beats/Publish/social.
