# Issue 295 — Remove render confirm dialog

## Evidence
- Design+Render+Merge opens native confirm, extension cannot see. No external API decision like Mosaic.
## Fix
- Remove confirm entirely, one click starts, persistent progress. Audit native confirm/alert, in-page only destructive.
- Other 253-10 defects listed, testing caveat, user verdict.
## Out of scope
- Mosaic/Publish/social.
