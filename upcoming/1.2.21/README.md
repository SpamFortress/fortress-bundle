# Upcoming 1.2.21 (pack inputs)

Pack inputs for `release-tools/fortress_pack.py --repo . --version 1.2.21 --base 1.2.20`:
- `tree/playbooks/email-fortress-checks.md`: now holds the five quiet-check definitions (ids, names, `CRON_TZ` schedules or trigger, exact prompts) moved out of `skills/email-fortress-start/SKILL.md`; its existing-routine and Auto-review rules now match step 11 of that skill.
- `whats-new.md` is the 1.2.21 section (one numbered item). `summary.md` is the README paragraph; the README also gets the same numbered list after the pack runs.

Template-text skills tracked here (not inside the tar): `skills/email-fortress-start/SKILL.md` (trimmed from 22,566 B to fit the 20,480 B cap) and `skills/<lane>-fortress-start/SKILL.md` markers `fortress-template: 1.2.21`; the tools skills are re-pinned and re-marked by the pack.
Feeds are a separate PR after the tag, as with 1.2.20.
