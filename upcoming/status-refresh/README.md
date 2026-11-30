# Status refresh (option A) — not a release

This folder is the source preview that 1.2.13 ships as `$FORTRESS_HOME/tools/compute_status.py` and `$FORTRESS_HOME/data/status-refresh.md`. The tarball is tagged only after the owner merges and later creates `v1.2.13`.

Each owner's bot recomputes counts from **that owner's local logs**, then rewrites **that owner's** existing status Pages. Actions stay in chat. The script hardcodes no owner data.

## When to run (check status)

- The owner says **check status** in chat.
- During the weekly check, when counts or check times have changed.
- After an opt-out batch, a new verdict, a receipt, or a Spy Dialer / STOP update.

## How

```bash
python3 compute_status.py --phone-home PATH --email-home PATH --out status.json
# optional: FORTRESS_PHONE_HOME, FORTRESS_EMAIL_HOME, FORTRESS_NOTES
```

Then rewrite the existing Pages in place (`WriteCanvas` / `EditCanvas` on the same canvas IDs — never new Pages) from that JSON. Optional `page-urls.json` next to the script maps `{home, phone, email, elder}` for that owner.

Put `last_refreshed_stamp` on every board and the line: `Say "check status" in chat to refresh`.

When a tab has a needs-you count, use this nav legend: `An amber number on a tab means it needs your attention. Hover over a tab for details.`

On the Homepage How it works list, use: `Harden your phone and mail first, then we go deeper into protecting your identity.`

On the Homepage How it works list, also use: `I draft letters and reports for you (demand letters, stop-contact letters, FTC complaints). Nothing is sent or filed until you say yes.`

In a Be advised banner about FTC or government impersonators, use: callers pretending to be the FTC or "the government" who say your money is at risk and tell you to move it to a "safe" account, or who promise to get back money you lost if you pay a fee first.

Label/count tables (two columns, a name and a number) must use `max-width: 360px` so the number sits next to the label. Do not stretch them full width. Leave Checks, Letters, and Status | Count | Meaning tables as they are.

On the Homepage Evidence tab, use: `Every spam call or text you report gets saved as evidence. When there's enough, I can write a letter or report for you, like a complaint to the FTC or a demand letter. Nothing is sent until you say yes. Your letters show up in a Letters tab once there's a draft.` Never put a raw `\uXXXX` escape in JSX text (it renders as those characters); use the real character or a JavaScript string.

Checks Status labels come from `compute_status.py`: `Scheduled` when `state` is `ok`, `Scheduled (unverified)` when it is not. The Checks tab key is: `Green = confirmed from logs. Hollow = scheduled but last run not confirmed.`

## Requirements covered here

1. `status.json` is sanitized: no personal names, emails, phone numbers, street addresses, dates of birth, or evidence IDs that embed a number.
2. Setup ticks, footnotes, and next-step copy are derived from this run's logs and `identity.md`, not from a prior owner's board.
3. Country and region come from `identity.md`. US-only copy (US catalog, three US credit bureaus, state-law wording) is used only when country is `US`.
4. Missing log files fail soft and yield an honest empty state (KPIs at 0, setup 0 done).

Also: letters and filed regulator reports are counted from disk; STOP clocks use `entity.entity_name` / `reverse_id.entity_name` and do not label a confirmed STOP as still running; a `protection` strip covers credit freeze, home-title / recording alert, breach watch, and settlements as status lines, not risk scores.

Copy bans: no "flip yourself", no "calm setup". No invented pins or counts.
