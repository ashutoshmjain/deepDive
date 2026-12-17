# Issue 252 Restore cut message but red cut remains
2026-12-17 06:51-06:54 PST screenshots Episode254: clicking red cut "which is exactly the mission..." shows persistent "Restored cut" message, but red strikethrough remains visually after browser refresh; header still Cuts 12 (-36.9s). Restore not persisted/rendered state mismatch, false success.
Fix restore cut persistence hub/local, UI rerender from saved edit state, cut count/duration update, render uses restored sentence. Regression click restore -> refresh -> red gone/count changes.
Screenshot originals Windows Screenshots around 06:51/06:54, reference only.
Additional user item 2026-12-17: sting flow preview includes adjacent cut words/sentences, defeating purpose. Preview must honor adjacent cuts; evaluate compile cost/cache, likely short local slice.
