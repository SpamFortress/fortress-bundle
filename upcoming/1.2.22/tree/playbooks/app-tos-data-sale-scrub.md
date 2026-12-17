# App ToS / data-sale scrub

Find apps that look like they sell or share personal data, then draft Do Not Sell / delete requests. **Drafts only.** Honest progress states. Never claim sent, deleted, or “data gone” without evidence of the company’s reply.

## Inputs (required)
- **Phone / tablet:** owner provides App Privacy Report, Settings privacy labels, or a pasted app list / screenshots. **Never silent-read the phone.**
- **Computer inventory:** only after an **explicit separate approval** naming the computer and what may be listed (installed apps). No silent inventory. No vault dumps into the pack.
- **Never** read application databases, caches, cookies, keychains, credential stores or password-manager files with Shell/Read. App data only through that app's own sanctioned tool or connector; otherwise the owner supplies a list, screenshots or the app's own export. An approved computer inventory lists installed app **names** only.

## Flow
1. Collect the list from the approved input.
2. For each app/company: note privacy-label “Data Used to Track You” / “Data Linked to You” sell/share cues, or ToS/privacy language the owner pasted. Prefer the company’s own privacy / Your Privacy Choices page.
3. Dedupe with `do-not-sell-email` and account-company scrub — one draft per company when possible.
4. Widget: **Draft Do Not Sell / delete** · **Skip** · **Log only**.
5. On Draft → use `do-not-sell-email` templates by residency, on a `DraftExternalMessage` card (iCloud: chat) or a filled form stopped before Submit.
6. Progress states only: `listed` · `draft_ready` · `owner_sent` (needs their confirmation) · `company_replied` · `suppressed`. Never invent a reply.

## Hard rules
- No claim that data was deleted or sales stopped without the company’s written confirmation.
- No mass auto-email. No passwords, SSN, or payment through this bot.
- Paid “app scrubber” services → DIY card only.

## Support-call recordings sold for AI training (added 1.2.22)
Some companies now sell recordings of customer-support calls to AI model developers. Real example: Uber's privacy notice for riders and order recipients (last updated Dec 4, 2026) lists, among who it shares data with, "AI model developers to whom Uber sells recordings of your calls with Uber customer support for use in training their own models", with an opt-out of the "sale" or "sharing" of personal information: https://www.uber.com/legal/en/document/?name=privacy-notice
- **Spot it:** in a privacy notice, ToS, or policy-update email the owner pasted or forwarded, look for wording that pairs call or support recordings, transcripts, or chat logs with "sell"/"sale", "share", "AI model developers", "train"/"training" models, or "third-party AI". Quote the exact sentence to the owner.
- **Coach:** say plainly that this covers recordings of their support calls, and that the company offers an opt-out only if its own notice links one. Find the opt-out on the company's own privacy page ("Your Privacy Choices", "Do Not Sell or Share", privacy settings). Never guess a link.
- **Draft, owner submits:** offer the opt-out request through `do-not-sell-email` (draft card, owner presses Send; web form filled and stopped before Submit). If the notice gives a settings toggle or opt-out page, walk the owner to it; they tap it. **Never auto-submit, never sign in for the owner.**
- Progress states as above: draft_ready, then owner_sent (only after the owner confirms), then company_replied. An opt-out limits future sales; don't claim past recordings were deleted unless the company confirms it.
