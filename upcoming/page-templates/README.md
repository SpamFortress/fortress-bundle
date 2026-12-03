# Status Page templates (option A)

Blank, reusable shape for the four boards: Homepage, Phone, Email, and Elder. A bot fills counts from `status.json` and rewrites that owner's **existing** canvas IDs. These templates are not a hosted app and have no acting buttons.

## Shared rules

- Same nav (Homepage / Phone / Email / Elder), KPI tiles, last-refreshed stamp, and "Say check status in chat to refresh."
- Nav legend when a tab has a needs-you count: "An amber number on a tab means it needs your attention. Hover over a tab for details."
- Palette: `#5B8DEF`, `#F0876A`, `#F2B65A`.
- At most two Callouts. Actions stay in chat.
- No "flip yourself" or "calm setup." No scare copy. No invented pins, geography, or counts.
- Use `status.json` → `copy` for board wording and `local_rules` for the owner's official registry and regulator names. US-only wording (US catalog, TCPA/7726, three US credit bureaus, state-law reject, FTC complaint offers, Do Not Sell) only when `identity.is_us` is true (that flag is also true for US territories such as Puerto Rico). When `identity.is_us` is false, use the non-US strings in `copy` and show `local_rules.summary` (or “not covered yet”) on Homepage, Phone, and Elder. When country is not set, use the generic “Appears after country of residence is set” copy — never default to US bureau or FTC wording.
- Hide empty pies and a Letters tab until data exists. If letters or filed reports are in `status.json`, show them.
- Label/count tables (two columns: a name and a number, such as Email | Count or Evidence | Count) must be wrapped at `max-width: 360px` so the number sits next to the label. Do not stretch them to the page width. Letters tables stay at `max-width: 560px`. Link-card lists stay at `max-width: 420px`. Checks tables use the full content width (no 800px cap). Shorten long Checks cells: a date with no clock is `Mon D, YYYY (date only)`; an unconfirmed status is `Unverified`; a missing last-run is `No log yet`. If a Checks table still cannot fit, keep horizontal scroll and show a hint above it: a small arrow icon and `Scroll sideways for more →`.
- Checks Status column: a confirmed last run shows "Scheduled" with a green filled dot; an unconfirmed last run shows "Unverified" with a hollow dot. Key under the table: "Green = confirmed from logs. Hollow = scheduled but last run not confirmed." The footnote should use the same "Unverified" wording.
- Center card and table titles (for example Verdicts logged, What's in the log, By status, Broker removals, Receipts by status, Checks, Letters).
- In-card tables (Email "What's in the log", Phone "By status") use width 100% so they fill the card; do not leave them left-aligned in a narrow wrapper. Standalone label/count tables stay at max-width 360px; Letters stay 560px; link-card lists stay 420px.
- All donuts are custom 200px rings (the Email Evidence "Verdicts logged" size), using the page palette (`#5B8DEF`, `#F0876A`, `#F2B65A`, then gray for a fourth part). Hover on a slice or a legend row highlights that part, dims the others, and shows a label/value/percent tooltip. The kit `Pie` is too small and is not used for these boards. Do not use the kit `Bars` for these boards either.
- Homepage Phone opt-outs, Homepage Email verdicts, and Phone "Broker removals": donut centered in the card with the same container, size, padding, and legend position (no horizontal nudge), so switching Homepage Phone/Email Details does not shift the donut. Legend at the lower left, with spacing all around.
- Email "Verdicts logged" keeps the side layout (donut left, legend right). Every donut legend uses the same larger body1 text and 12px color dots as Phone Evidence "What's logged" (`largeLegend` defaults on), including pill hit boxes. Card titles stay centered.
- All bar charts use the custom ThickBars style of Email "Receipts by status": about 12px thick, label and count above each bar, the same spacing and track, and the same hover/tooltip behavior. Fill width is the share of the total (the same rounded percent as the tooltip), not scaled to the largest row. Every fill uses full-strength #5B8DEF (or a per-row semantic color if one is defined); do not tint non-max rows gray. Keep the gray track and hover dimming. Do not stretch three rows to fill the whole card. Phone Evidence "Where it came from (vs your state)" uses ThickBars, not the kit Bars.
- Legend and custom bar-label hover targets hug their content (`inline-flex`, `width: fit-content`, padding about `4px 10px`, rounded pill). Gaps between rows are not hit targets. Hovering a legend pill highlights the slice or bar and does not show a floating tooltip; slice and bar-track hover still show a tooltip next to the pointer.
- A centered title on a capped-width table (Letters at 560px, or any other narrow table with a title) must sit inside the same max-width wrapper as the table, so the title is centered over that table, not the full page.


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
- **Homepage How it works letters bullet:** use `copy.how_it_works_letters` from `status.json`. For a US owner that is: "I draft letters and reports for you (demand letters, stop-contact letters, FTC complaints). Nothing is sent or filed until you say yes." For a non-US owner it names the local regulator (or “your local regulator”) instead of the FTC.
- **Be advised impersonator clause:** use `copy.be_advised_impersonator`. The US string may mention the FTC; the non-US string says “a government agency or regulator” and must not name the FTC.
- **Homepage Evidence copy:** use `copy.homepage_evidence`. Do not use a raw `\u2192` (or other `\uXXXX`) in JSX text — it shows as those characters on the page. Use a real character or put the escape in a JavaScript string.
- **Local rules line:** on Homepage, Phone, and Elder, show `local_rules.summary` when present (official registry and regulator names, or an honest “not in the pack yet” line).
- **Phone:** opt-out pie, evidence pie and geography bars (omit a zero "elsewhere US" bar or mention 0 in text), Letters tab when `letters` is non-zero, STOP clocks from `phone_evidence.stop_clocks`.
- **Email:** verdict pie, receipts (including `receipts_filed` and an FTC report number when present), empty who-sold globe until pins exist.
- **Elder:** coaching content plus stamp, refresh line, nav badge, and a short Protection / needs-you line. Do not force pies onto Elder.

## Check-status loop

1. Run `upcoming/status-refresh/compute_status.py` against this owner's trees.
2. Confirm the JSON PII scan is clean (the script exits non-zero if it finds a leak).
3. Rewrite the existing Pages in place from the JSON. Never create a second set of boards.
