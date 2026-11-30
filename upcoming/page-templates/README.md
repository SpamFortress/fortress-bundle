# Status Page templates (option A)

Blank, reusable shape for the four boards: Homepage, Phone, Email, and Elder. A bot fills counts from `status.json` and rewrites that owner's **existing** canvas IDs. These templates are not a hosted app and have no acting buttons.

## Shared rules

- Same nav (Homepage / Phone / Email / Elder), KPI tiles, last-refreshed stamp, and "Say check status in chat to refresh."
- Nav legend when a tab has a needs-you count: "An amber number on a tab means it needs your attention. Hover over a tab for details."
- Palette: `#5B8DEF`, `#F0876A`, `#F2B65A`.
- At most two Callouts. Actions stay in chat.
- No "flip yourself" or "calm setup." No scare copy. No invented pins, geography, or counts.
- US-only wording (US catalog, TCPA/7726, three US credit bureaus, state-law reject) only when `identity.is_us` is true.
- Hide empty pies and a Letters tab until data exists. If letters or filed reports are in `status.json`, show them.

## Protection strip (status lines, not scare KPIs)

Render `status.json` → `protection.items` on the Homepage (and a one-line version on Elder). Suggested labels:

- Credit freeze — `not_started` / `done` / `not_applicable`
- Home title / recording alert — `not_started` / `no_official_signup_found` / `signed_up` / `not_applicable`
- Breach watch (Have I Been Pwned) — `not_enrolled` / `enrolled`
- Open settlements — `none_open` / `none_on_file` / `open`

One line of follow-up: "These are status lines, not risk scores. Say the name of any item in chat to work on it."

Do not add a red "at risk" tile, a fake map, or a countdown.

## Board-specific

- **Homepage:** combined KPIs, Protection strip, setup checklist driven by `setup.home`, Checks for both lanes. How it works bullet (Homepage only): "Harden your phone and mail first, then we go deeper into protecting your identity."
- **Phone:** opt-out pie, evidence pie and geography bars (omit a zero "elsewhere US" bar or mention 0 in text), Letters tab when `letters` is non-zero, STOP clocks from `phone_evidence.stop_clocks`.
- **Email:** verdict pie, receipts (including `receipts_filed` and an FTC report number when present), empty who-sold globe until pins exist.
- **Elder:** coaching content plus stamp, refresh line, nav badge, and a short Protection / needs-you line. Do not force pies onto Elder.

## Check-status loop

1. Run `upcoming/status-refresh/compute_status.py` against this owner's trees.
2. Confirm the JSON PII scan is clean (the script exits non-zero if it finds a leak).
3. Rewrite the existing Pages in place from the JSON. Never create a second set of boards.
