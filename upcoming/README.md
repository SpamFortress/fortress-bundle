# Upcoming: status pages and check-status refresh

Source preview for a later Fortress bundle. **This is not a release, tag, or tarball.**

Contents:

- `status-refresh/compute_status.py` — generic recount script (country-aware, fail-soft, sanitized JSON).
- `page-templates/` — how to fill the four status Pages, including the Protection strip.
- `playbooks/credit-freeze-planner.md` — freeze planner plus a "Property records alert (not a freeze)" section.

Check-status may be bundled from this folder once a release is approved. Items 1–4 of the Nov 29, 2026 gap audit (sanitize, no owner hardcoding, country fork, fail-soft empty state) passed the local test suite before this PR was opened.
