# Upcoming 1.2.19 (WIP: not packed, not tagged)

Pack inputs for `release-tools/fortress_pack.py --repo . --version 1.2.19 --base 1.2.18`:
- `tree/` holds replacement bundle files by tar path. Phone: `assets/tools/fortress_update.py` (shared), `playbooks/phone-getting-started.md`,
  `playbooks/phone-setup-first.md`, `playbooks/fortress-pair-handshake.md` (shared; Email please review). Email adds its own files by `git am`.
- `whats-new.md` is the 1.2.19 section. Email replaces the placeholder bullet.
- `summary.md` is the README paragraph.

Template-text skills tracked here (not inside the tar): `skills/<lane>-fortress-start/SKILL.md` and `skills/<lane>-fortress-tools/SKILL.md`.
The pack runs once, after Email's patches land. Feeds are a separate PR after the tag.
