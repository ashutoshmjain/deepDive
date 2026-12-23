# Issue 272 — One button: Design + Render + Merge both formats

## Evidence
- 271 landed deepDive 999c874/mdIngest 64f58f6: CRF30, safe zone, separate vertical card, Re-render both formats parallel.
- Gap: Design this clip / Re-merge still separate. User: no intermediate states, test only after merge; Patch separate. TOC typed deterministic, no AI design in this process.
- Mock defect-specs/mocks/issue-272-one-button.html: one button right pane just above Manim configurator.

## Requirements
1. One button right pane above configurator: "Design + Render + Merge both formats". Pipeline design (stored/configurator) -> Manim render -> merge horizontal+vertical parallel, per-stage/per-format % on button/card, persistent copyable result.
2. Remove Design this clip, Re-render both formats, Re-merge buttons. Patch stays separate.
3. Failure isolation: one format fails, other completes, message names failed stage/format, retry one button.
4. Tests button singularity/placement/pipeline order/parallel/failure, suites+smoke both, mirror, residue, Build Summary.
5. Manual one click, test after merge only.

## Out of scope
- Patch, Publish, Mosaic, social, layout/kinds.
