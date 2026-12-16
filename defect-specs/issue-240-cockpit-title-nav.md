# Issue 240 Cockpit title/nav
Screenshot 2026-12-15 19:35 PST check last three Windows Screenshots reference only.
Replace brand SHUTRI MD² with COCKPIT. Top-right four destination buttons Workspace/Cutroom/Beats Studio/Docs; remove Cockpit self-link. Preserve episode context, style, Research/Podcast/Reels tabs.
Mock mocks/issue-240-cockpit-title-nav.html simplified full-page layout, preserve existing components/style.
Accept nav destinations work, no layout break, smoke pass.


## Build Summary
- **Date**: 2026-12-15 (WSL, agy)
- **Changes**:
  - `ingest/cockpit.html`: Replaced top-left brand `S H U T R I  md²` (`deepdive.shutri.com` link) with `COCKPIT` (`<span class="brand-wordmark" id="cockpit-brand-wordmark">COCKPIT</span>`), keeping existing Warm Sand styling and `Research` / `Podcast` / `Reels` middle tabs.
  - `ingest/cockpit.html`: Removed the `Cockpit` self-link (`#btn-nav-cockpit`) from `#cockpit-app-nav` and `updateCockpitAppNavLinks()`, leaving the four destination buttons in order: **Workspace**, **Cutroom**, **Beats Studio**, **Docs**, while preserving episode context (`?project=episode_<ep>`, `?ep=<ep>`).
  - `ingest/tests/test_issue_238_cockpit_nav.py`: Updated assertions to verify the `COCKPIT` brand (no `SHUTRI MD`), exact 4-button top-right nav (no `#btn-nav-cockpit` self-link), preserved middle tabs and episode context links, and `node --check` JS syntax.
  - Mirrored `ingest/cockpit.html` and `ingest/tests/test_issue_238_cockpit_nav.py` to `mdIngest` (`check_fanout.py`: all pairs in sync).
- **Verification**:
  - Unit tests (`test_issue_238_cockpit_nav.py`, `test_issue_239_cockpit_right_pane.py`, `test_cockpit_js_syntax.py`, `test_narrative_streamline.py`): 13/13 PASS.
  - `python3 scripts/smoke_regression.py`: **PASS (17/17 checks, 0 failed)**.
  - Pre-existing dirty-tree residue left untouched in both repos.
