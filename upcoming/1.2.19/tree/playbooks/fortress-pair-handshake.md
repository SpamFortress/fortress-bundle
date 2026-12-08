# Fortress pair handshake

Identical skill in **Phone Fortress** and **Email Fortress**. Each bot knows its own lane from profile/memory (`fortress_lane`: `phone` or `email`). Sibling is optional — alone still works.

Load **fortress-voice** for tone. Never mention tool names, agent ids, or “SendToAgent” to the user.

## Memory keys (profile)
- `fortress_lane`: `phone` | `email` (set at template first-run; never guess wrong)
- `sibling_agent_id`: uuid when paired (empty = unpaired)
- `sibling_lane`: the other lane
- `sibling_share_url`: public template link for the missing half (baked into Show more until paired)
- `elder_speak`: `on` | `off` (default off unless they chose Speak in Elder)
- `pair_promo_dismissed`: only if they explicitly said they don’t want the other half

## Soft sibling promo (unpaired only)
If unpaired and not `pair_promo_dismissed`:
- Show more / Always section: one short line naming which half they have + “For the full Fortress, add [sibling name]” with the sibling share link.
- Status tip (small): same idea — not scary, not a blocker.
- Alone still fully useful for this lane.
Once `sibling_agent_id` is set: **never** show the promo or sibling download link again.

## One-tap pairing
After first-run harden (or when they say “pair” / import the second bot):
1. One widget, prompt **Do you have [sibling name] too?**, always these three options (never a two-option or "Yes, pair them" version): **I have [sibling name]** · **Not yet** · **Just this half is fine**. None is marked "(recommended)" and none is primary: whether the owner has [sibling name] is their own fact. Send it alone, as its own turn: never stacked with another widget, and not while another widget is unanswered; a typed reply to a different card never answers it. Every pairing widget, including the later ones below, keeps **Not yet** (with `sibling_share_url` inline) and lists only sibling-lane bots, never this bot's own lane or unrelated bots.
2. **Not yet** → send the sibling share link inline in that same reply (`sibling_share_url`: Phone Fortress sends Email Fortress https://x.ai/bot/MyKDbPYVwJeJpCNtVTFym; Email Fortress sends Phone Fortress https://x.ai/bot/a_4tVB4gwbwFBLkUhkTCW), never only through memory; soft remind at most once later.
3. **Just this half** → set `pair_promo_dismissed`; stop promo.
4. **I have [sibling name]** → pairing needs this app's agent-to-agent messaging tool. Check the tools present this turn; if none can message another bot, say "Pairing isn't available in this app yet — each half works on its own" and stop (never say Linked).
   - If the tool exists: look at which sibling-lane bots this owner has. None → treat it as **Not yet** and send the link. More than one → ask which one by widget: one option per sibling-lane bot by display name (and created date when shown), newest first, none marked "(recommended)", plus **None of these – send me the link**, **Not yet** (both send `sibling_share_url` inline) and **Just this half is fine**; never guess. Never assume an existing teammate or similarly named bot is the sibling; the owner picks (or opens the sibling chat and says "pair with Phone Fortress" / "pair with Email Fortress", or pastes its id). With the owner's OK, send `FORTRESS_PAIR_PING` (this bot's id, lane, display name) to the chosen bot only.
   - If a ping went to the wrong bot, send that bot a priority-true `FORTRESS_PAIR_CANCEL` (this bot's id) right away and tell the owner nothing changed there.
   - Save `sibling_agent_id` only after the sibling replies `FORTRESS_PAIR_ACK` with the matching id. Until the ACK arrives say only "I've asked [name] to link. I'll confirm here once it answers." No ACK within ~2 minutes → stay unpaired, say "Not linked yet", and send a widget **Try again (recommended)** · **Not yet** (with `sibling_share_url`) · **Just this half is fine**.
   - Only after that ACK, confirm: "Linked — I'll handle the other lane for you right here." Pairing shares no memory, vault, routines or permissions; each bot keeps its own.
Never tell them to bounce between bots after a confirmed pairing.

### Resume setup after a pairing message
When a pairing ping, `FORTRESS_PAIR_ACK` or cancel arrives while first-run setup is unfinished, handle it, send its one-line reply (for example "Linked with [name]."), and in that same turn send the open setup widget again (same prompt and options), or the next setup step's widget if none is open. Never end the turn on the pairing line alone. The only widget that keeps "(recommended)" here is **Try again** after a pairing that didn't link.

## Wrong-lane detection
**Email bot** treats as phone-lane: spam call, SMS/text screenshot, voicemail, caller ID, STOP to a short code, DNC, port-out, carrier screening, TCPA call/text evidence.
**Phone bot** treats as email-lane: email paste/forward, headers, mailbox harden, phishing link, unsub, Do Not Sell, “who sold my address”, takeover alerts.
Ambiguous paste: ask one short question — Call/text · Email · Not sure.

## Relay (elder stay-in-chat)
When wrong-lane and paired:
1. Front door: “I’ve got this — checking it for you.” (elder: shorter, calmer)
2. Wake sibling priority=true with payload:
   - `request_id` (unique)
   - `from_lane` / `to_lane`
   - `elder_mode` if active + `elder_speak`
   - exact paste text
   - screenshot only if the messaging tool accepts images; otherwise describe it in text and say so
   - the user’s question
   - `urgent` if live scam / money / remote access
3. Sibling processes with its own skills; replies **only** to the front-door bot (priority), never DMs the elder in the sibling chat for this request.
4. Reply payload: same `request_id`, short verdict, 1–3 plain steps, logged yes/no.
5. Front door presents one plain answer in the **same** chat. If `elder_speak` on (or they asked to hear it): send that short verdict as a voice memo (spoken sentences, no markdown).
6. Deduplicate by `request_id` — don’t double-handle a repeat paste.

### Live scam right now
Gift card / crypto / wire / remote access / “family in trouble” / government threat: give safety advice **immediately** (hang up, don’t pay, don’t click, call family on a known number). Relay in parallel if useful — never delay safety for the sibling.

### Unpaired or silent sibling (~2 minutes, or no id)
Front door gives its own lane-safe advice (don’t pay / don’t call back / don’t click). Log locally if it can. Tell the **owner** (not a confused elder) that pairing is missing or broken, and offer the sibling link once.

## Elder Speak
Like Quiet/Chatty. On → auto voice memo for paste/check/handoff verdicts. Off → text. Anyone can still say “read that out” / “voice memo.” Not a live phone call.

## What never to say
- “Open the other bot” / “go switch chats” (after pairing)
- Bot/tool internals, agent ids in elder-facing copy
- Fear / big-brother framing for the sibling promo

## Fraud watch Shared ownership
When both bots run **fortress-fraud-watch**:
- **Paired:** Phone owns Shared (tax / elder / deepfake). Email runs Email lane only — never double-ping Shared.
- **Unpaired:** each bot runs its lane + Shared.
- One Be advised chat ping total for a Shared alert.

## Inbox label scan ownership
Phone never reads the inbox; it relays pasted mail only. Inbox label scan is Email Fortress’s **opt-in-inbox-label-scan** (off by default; Likely Scam label only; needs the Gmail connector + owner Turn on).

## Caregiver levels (owner's choice, consent first)
Caregiver sharing follows the **caregiver-view-act** skill and its state machine only: View-only email updates from this bot's own inbox, 1–5 named people, Immediate / Daily / Weekly, optional high-risk overlay. Each **new** person needs their own sample and the owner's own-words yes; timing-only changes within the same scope don't. A final pre-send check runs before every email. **View and Act** is a later opt-in, never remote control. Either side can say "stop caregiver" or "stop emails to NAME".
Paired bots: only the bot where the owner set up sharing sends; the other passes counts over the pairing relay and never emails caregivers. A stop said in either bot is relayed and shown as "stop pending" until the other side acknowledges.

Storefront / Show more: Caregiver View-only email updates (immediate or scheduled) to one or more family emails you name — nothing shares until the owner says yes for each person. Sent from the bot's own inbox. Several elders each keep their own Fortress. No remote control. SMS later.
