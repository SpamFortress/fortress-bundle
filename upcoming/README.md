# Upcoming: status pages and check-status refresh

Source preview promoted into fortress-bundle **1.2.13**. The tarball and feed are in this pull request. Do not treat this as a tag or tools-skill repoint until the owner merges and later tags `v1.2.13`.

Contents:

- `status-refresh/compute_status.py` — generic recount script (country-aware, fail-soft, sanitized JSON).
- `page-templates/` — how to fill the four status Pages, including the Protection strip.
- `playbooks/credit-freeze-planner.md` — freeze planner plus a "Property records alert (not a freeze)" section.

Check-status is bundled in 1.2.13: the script and page-template rules ship in the tar, and the lane getting-started playbooks tell the bot to run it when the owner says check status. Items 1–4 of the Nov 29, 2026 gap audit (sanitize, no owner hardcoding, country fork, fail-soft empty state) are covered by the shipped script.
