# Status refresh (option A) — not a release

This file ships as `$FORTRESS_HOME/data/status-refresh.md` with `$FORTRESS_HOME/tools/compute_status.py` in the 1.2.14 tools package. The tarball is tagged only after the owner merges and later creates `v1.2.14`.

Each owner's bot recomputes counts from **that owner's local logs**, then rewrites **that owner's** existing status Pages. Actions stay in chat. The script hardcodes no owner data.

## When to run (check status)

- The owner says **check status** in chat.
- During the weekly check, when counts or check times have changed.
- After an opt-out batch, a new verdict, a receipt, or a Spy Dialer / STOP update.

## How

```bash
python3 $FORTRESS_HOME/tools/compute_status.py --phone-home PATH --email-home PATH --out status.json
# optional: FORTRESS_PHONE_HOME, FORTRESS_EMAIL_HOME, FORTRESS_NOTES
```

Then rewrite the existing Pages in place (`WriteCanvas` / `EditCanvas` on the same canvas IDs — never new Pages) from that JSON. Optional `page-urls.json` next to the script maps `{home, phone, email, elder}` for that owner.

Put `last_refreshed_stamp` on every board and the line: `Say "check status" in chat to refresh`.

When a tab has a needs-you count, use this nav legend: `An amber number on a tab means it needs your attention. Hover over a tab for details.`

On the Homepage How it works list, use: `Harden your phone and mail first, then we go deeper into protecting your identity.`

On the Homepage How it works list, also use `copy.how_it_works_letters` from `status.json` (US owners: FTC complaints; non-US owners: the local regulator, never default FTC wording).

In a Be advised banner about government impersonators, use `copy.be_advised_impersonator` (the US string may mention the FTC; the non-US string must not).

Label/count tables (two columns, a name and a number) must use `max-width: 360px` so the number sits next to the label. Do not stretch them full width. Leave Checks, Letters, and Status | Count | Meaning tables as they are.

On the Homepage Evidence tab, use `copy.homepage_evidence`. Never put a raw `\uXXXX` escape in JSX text (it renders as those characters); use the real character or a JavaScript string. Show `local_rules.summary` on Homepage, Phone, and Elder when present.

Checks Status labels come from `compute_status.py`: `Scheduled` when `state` is `ok`, `Scheduled (unverified)` when it is not. The Checks tab key is: `Green = confirmed from logs. Hollow = scheduled but last run not confirmed.`

## Requirements covered here

1. `status.json` is sanitized: no personal names, emails, phone numbers, street addresses, dates of birth, or evidence IDs that embed a number.
2. Setup ticks, footnotes, and next-step copy are derived from this run's logs and `identity.md`, not from a prior owner's board.
3. Country and region come from `identity.md`. A two-letter code or a common name (United Kingdom, UK, Deutschland, Germany, Puerto Rico) is accepted; UK maps to GB. US territories (PR, GU, VI, AS, MP) set `identity.is_us` true. US-only copy (US catalog, three US credit bureaus, state-law wording, FTC/TCPA/Do Not Sell letter offers) is used only when `identity.is_us` is true. Non-US boards get `local_rules` from `international.json` or an honest “not in the pack yet” line. If country is not set, show “Appears after country of residence is set” — never the US bureau plan. If a check last-run is a date with no clock, label it as a date only; do not show 12:00 AM. If `active-alert.json` cannot be parsed, warn on stderr rather than silently treating it as no alert. Fraud-watch last-run prefers `posted_at` when present.
4. Missing log files fail soft and yield an honest empty state (KPIs at 0, setup 0 done).

Also: letters and filed regulator reports are counted from disk; STOP clocks use `entity.entity_name` / `reverse_id.entity_name` and do not label a confirmed STOP as still running; a `protection` strip covers credit freeze, home-title / recording alert, breach watch, and settlements as status lines, not risk scores.

Copy bans: no "flip yourself", no "calm setup". No invented pins or counts.
