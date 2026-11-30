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
- Label/count tables (two columns: a name and a number, such as Email | Count or Evidence | Count) must be wrapped at `max-width: 360px` so the number sits next to the label. Do not stretch them to the page width. Leave multi-column Checks, Letters, and Status | Count | Meaning tables at their existing width.
- Checks Status column: a confirmed last run shows "Scheduled" with a green filled dot; an unconfirmed last run shows "Scheduled (unverified)" with a hollow dot. Key under the table: "Green = confirmed from logs. Hollow = scheduled but last run not confirmed." The footnote should use the same "Scheduled (unverified)" wording, not an undefined "Unverified" term.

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
- **Homepage How it works letters bullet:** "I draft letters and reports for you (demand letters, stop-contact letters, FTC complaints). Nothing is sent or filed until you say yes."
- **Be advised FTC / government impersonator clause:** callers pretending to be the FTC or "the government" who say your money is at risk and tell you to move it to a "safe" account, or who promise to get back money you lost if you pay a fee first.
- **Homepage Evidence copy:** "Every spam call or text you report gets saved as evidence. When there's enough, I can write a letter or report for you, like a complaint to the FTC or a demand letter. Nothing is sent until you say yes. Your letters show up in a Letters tab once there's a draft." Do not use a raw `\u2192` (or other `\uXXXX`) in JSX text — it shows as those characters on the page. Use a real character or put the escape in a JavaScript string.
- **Phone:** opt-out pie, evidence pie and geography bars (omit a zero "elsewhere US" bar or mention 0 in text), Letters tab when `letters` is non-zero, STOP clocks from `phone_evidence.stop_clocks`.
- **Email:** verdict pie, receipts (including `receipts_filed` and an FTC report number when present), empty who-sold globe until pins exist.
- **Elder:** coaching content plus stamp, refresh line, nav badge, and a short Protection / needs-you line. Do not force pies onto Elder.

## Check-status loop

1. Run `upcoming/status-refresh/compute_status.py` against this owner's trees.
2. Confirm the JSON PII scan is clean (the script exits non-zero if it finds a leak).
3. Rewrite the existing Pages in place from the JSON. Never create a second set of boards.
