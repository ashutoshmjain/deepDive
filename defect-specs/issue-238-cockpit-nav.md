# Issue 238 Cockpit nav
Screenshot 2026-12-15 18:07 PST check last three Windows Screenshots reference only.
Cockpit top-right only Workspace; Cutroom has Workspace/Cockpit/Beats Studio/Docs.
Fix Cockpit top-right all four links: Workspace, Cutroom, Beats Studio, Docs. Preserve episode context where applicable. Same style/order all apps.
Accept: navigate each, return Cockpit, no layout break.


## Build Resolution (2026-12-15)
- Added unified top-right 5-app navigation pill bar (`.cockpit-app-nav`, `#cockpit-app-nav`) to `ingest/cockpit.html` matching `defect-specs/mocks/issue-238-cockpit-nav.html` and Cutroom's order:
  - **Workspace** (`#btn-workspace`, `data-workspace-home`) → `http://<host>:8088/`
  - **Cockpit** (`#btn-nav-cockpit`, active pill with `aria-current="page"`) → `http://<host>:8088/cockpit.html#<ep>`
  - **Cutroom** (`#btn-nav-cutroom`, `data-cutroom-home`) → `http://<host>:8000/curator.html?project=episode_<ep>`
  - **Beats Studio** (`#btn-nav-beats`, `data-beats-home`) → `http://<host>:8001/beats.html?ep=<ep>`
  - **Docs** (`#btn-nav-docs`, new tab) → `http://<host>:8000/docs/documentation.html`
- Added `updateCockpitAppNavLinks()` wired to `DOMContentLoaded` and `loadEpisode()` so Cutroom (`?project=episode_<ep>`), Beats Studio (`?ep=<ep>`), and Cockpit (`#<ep>`) dynamically preserve the active episode context across host/port normalizations from `workspace-link.js`.
- Added unit test `ingest/tests/test_issue_238_cockpit_nav.py` and mirrored `ingest/cockpit.html` + test to `mdIngest` (`check_fanout.py` all pairs byte-identical).
- Verified: 12/12 Cockpit unit tests (`test_issue_238_cockpit_nav`, `test_cockpit_js_syntax`, `test_narrative_streamline`) OK, `smoke_regression.py` **17/17 PASS** (0 console/page/HTTP≥400 errors).
