# Issue 255 Beats parallel design merge race
Where: Beats Studio Episode252 P9/P10, Windows 2026-12-18 12:45 PST screenshot original Windows Screenshots check last three, reference only never commit.
Finding: P9 TOC rerender and P10 first TOC design started parallel. P9 completed. P10 Manim ready 126.33s, 6 stages, but no composite, UI says click Merge now. First design should design+merge together.
Fix: investigate shared job/state/polling; per-clip job isolation, queue or explicit busy state, auto-merge after first design even parallel, persistent copyable status, no false success. Preserve Design this clip, Merge now, Strip final sting states explicitly.
Verify: parallel rerender+first design both complete+merge; single design unchanged; full pytest+smoke both repos; mirror mdIngest; append Build Summary before commit/push both; residue report.
