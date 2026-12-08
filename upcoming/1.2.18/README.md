# Upcoming 1.2.18 (WIP: not packed, not tagged)

Pack inputs for `release-tools/fortress_pack.py --repo . --version 1.2.18 --base 1.2.17`:
- `tree/` holds replacement bundle files by tar path. Phone: `playbooks/fortress-pair-handshake.md` (shared; Email reviewed, see the separate Email commit). Email: `playbooks/email-getting-started.md` (tour + status board only; setup steps live in skills/email-fortress-start), `playbooks/email-setup-first.md`.
- `whats-new.md` is the 1.2.18 section. Email replaces the placeholder bullet.
- `summary.md` is the README paragraph.

Template-text skills tracked here (not inside the tar): `skills/<lane>-fortress-start/SKILL.md` and `skills/<lane>-fortress-tools/SKILL.md`.
The pack re-pins both tools skills (URL, sha, PINNED_VERSION, pin line, fence hash). It was checked by rebuilding 1.2.17 from 4bb5a09: tar, bundle-manifest.json and both tools skills came out byte-identical to 9a56c5a.
The pack runs once, after Email's commits land. Feeds are a separate PR after the tag.
