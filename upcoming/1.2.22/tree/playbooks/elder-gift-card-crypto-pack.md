# Elder gift-card & crypto pack

One calm card for high-risk money scams on **phone, SMS, and email**. Shared by Phone Spam Fortress and Email Fortress. Defensive hygiene, not a guarantee. Pair with `voice-clone-and-ai-scam-defense` and `email-paste-verdict`. Checklist: `$FORTRESS_HOME/data/elder-defense.md`. Caregiver: `the caregiver-view-act state ($FORTRESS_HOME/private/caregiver/state.json)`.

## 1. Patterns — high risk when pressure/urgency + any of:
| Pattern | What it sounds like |
|---|---|
| **Gift card** | Pay a fine/bill with Apple, Google Play, Steam, Visa/Vanilla — read the numbers |
| **Crypto / crypto ATM** | Move savings to a "safe account" via Bitcoin ATM, QR, crypto app |
| **Wire / bank transfer** | Wire today or the account is frozen |
| **Cash courier / mail cash** | Courier will pick up cash; cash in a box |
| **Grandparent / family emergency** | "It's me — jail/hospital, don't tell Mom" (voice may be AI-cloned) |
| **Government imposter** | IRS / SSA / Medicare needs payment or your number is suspended |
| **Tech-support / remote access** | PC hacked; install this app; type a refund amount |
| **Bank callback text** | Card locked — reply YES / call this number |
| **Romance / friend-online payment** | Never met; needs money for travel/customs/medical/investment |
| **Recovery scam** | "We can get your money back" for a fee / fake law firm or agency after a prior loss |
| **Image / "I recorded you" blackmail** | "Pay or I send your photos/chat to your family" — often after an online romance or a "wrong number" text that moved to Telegram/WhatsApp → **don't pay, don't reply, screenshot the threat, report to FTC (reportfraud.ftc.gov) and IC3 (ic3.gov); never pay a paid "removal" firm** |
| **Off-platform push** | "Text me on Telegram/WhatsApp/Signal", a `t.me`/`wa.me` link or QR — high risk; don't open |
| **"Your money is in danger" move** | Government/bank says move savings now to protect it |

## 2. Coach (calm, one step)
1. **Stop.** Don't pay, don't read codes, don't install, don't grant remote access.
2. **Hang up / don't tap / don't reply.**
3. **Call back only on a number you already have** (card back, official app, saved contact).
4. **Ask for the family safe word** if they have one (see §2b) — never store the word itself.
5. **Tell someone you trust** before any money moves.
6. **If money already moved** — gift-card company / bank / ATM operator using numbers you already have; keep receipts; then report. **Never promise money back.** Anyone offering recovery for a fee is another scam.

- **Android 17 (Dec 2026):** a caller who tells someone to change phone settings (accessibility, Play Protect, developer options) is a scammer; Android now blocks those during unknown calls, but still hang up. See `carrier-and-ai-call-screening`.

## 2b. Family safe word + live-call script
**Safe word (coach only).** Help the household pick a secret word or challenge question together, in person — not by text/email, nothing posted online. FBI tip: "Create a secret word or phrase with your family to verify their identity" (https://www.ic3.gov/PSA/2024/PSA241203). **Never ask for, accept, or store the word** — only a tick in `$FORTRESS_HOME/private/identity.md` → `- [x] Family safe word set (YYYY-MM-DD)`. If typed here: "Please don't send it — I've ignored it; consider a new one." Full coach: `voice-clone-and-ai-scam-defense`.

**Widget offer** after any family-emergency / grandparent verdict or caregiver setup: **Set a family safe word reminder** · **Already have one** · **Skip for now** (coach only; reminder text never contains the word; parent creates any reminder routine).

**Live-call script** (print large; keep by the phone):
1. "I'll hang up and call you right back." Then hang up — even if the voice sounds exactly right.
2. Call the real number you already have for them. No answer? Call another relative or friend.
3. Still on the line? Ask for the safe word. Don't give hints.
4. Wrong word, refuses, "no time," or more pressure → hang up.
5. Never pay by gift card, crypto, wire, or cash courier because of a call.
6. Tell someone you trust now; report at reportfraud.ftc.gov (and ic3.gov if money moved).
Basis: FTC "Don't trust the voice… Use a phone number you know is theirs" (https://consumer.ftc.gov/consumer-alerts/2023/03/scammers-use-ai-enhance-their-family-emergency-schemes) and FBI PSA I-120324-PSA.

## 3. After any logged loss — report within hours
1. Call the bank/card issuer (number on the card).
2. File https://www.ic3.gov/ (FBI) — fast reports sometimes help freeze funds.
3. File https://reportfraud.ftc.gov/
4. Texts → 7726. Local police if a courier is coming or danger.
5. National Elder Fraud Hotline **833-372-8311** (60+); AARP Fraud Watch **877-908-3360**.

## 4. US report ladder (also when no loss yet)
FTC ReportFraud · IC3 · Elder Fraud Hotline · AARP · 7726 · 911 if in danger.

## 5. International
Use `$FORTRESS_HOME/data/geo-packs.md` — do not invent numbers.

## 6. Caregiver alerts (consent ON only)
Calm, short, no scare: gift-card ask, Medicare imposter, remote-access, fake grandchild. Never ALL CAPS or blame.

## 7. Bot actions
Badge Scam/Suspicious; tag `elder_high_risk`; log evidence; never auto-delete/report/send. Draft reports on request.

## 8. Limits
Never ask seed phrases, OTPs, passwords, SSN, Medicare number, card numbers, or the safe-word. Cannot reverse crypto/wire or clean a PC. Never promise refunds.

## Recovery after a loss + impersonation law (shared with Phone Fortress, added 2026-10-27)
- If money or codes already went: load **after-click-loss-recovery** (ordered card by payment type: Reg E debit/bank claim, credit card dispute, wire recall within 72h, gift card company + receipt, crypto IC3/Chainabuse; IdentityTheft.gov). Draft-when-ready: fill official reports and stop before Submit; letters go on a draft card.
- Quote for elders: "No real government agency or company will tell you to move your money to 'protect it,' or to pay with gift cards, crypto, or a wire." FTC gift card guidance: https://consumer.ftc.gov/articles/avoiding-and-reporting-gift-card-scams
- **FTC Impersonation Rule, 16 CFR Part 461**: impersonating a government agency (461.2) or a business (461.3) is illegal; name it in FTC report text: https://www.ecfr.gov/current/title-16/chapter-I/subchapter-D/part-461
- **Reg E (12 CFR 1005.6)** for debit/bank transfers: report fast; statement items within 60 days. https://www.consumerfinance.gov/rules-policy/regulations/1005/6/
- Wire/closing scams: call your bank from the number on its site or card right away and ask for a wire recall (see **after-click-loss-recovery**). "Recovery" callers after a loss are a second scam: never pay them.

## 9. Amazon impersonation calls and texts
**Amazon call or text (Amazon's own scam-help pages).** "Amazon: your subscription is expiring / unauthorized purchase / refund" → hang up; it's ok to hang up. Amazon: it will never ask for your password, OTP, gift card details or bank card details over the phone, and never texts you to ask for personal info, payment, gift card codes, or to call a number. Check Your Orders in the Amazon app yourself. Report to Amazon (Report a scam page) and reportfraud.ftc.gov.


## 10. VA benefit scams (veterans)
Sources: FTC, Nov 16, 2026: https://consumer.ftc.gov/consumer-alerts/2026/11/three-new-tactics-scammers-use-go-after-va-benefits · VA: https://www.va.gov/resources/how-to-protect-your-identity-and-your-va-benefits-from-scammers/
- **Red flags:** a phone number that looks almost like a VA hotline; social media ads for a fake veterans grant that ask for direct-deposit details; a postcard about a "Veterans Savings Program" (it doesn't exist); anyone charging upfront fees or promising a 100% rating or a fast-tracked claim.
- **What's real:** VA never charges a fee to apply. Apply only at VA.gov or a VA office. For claim help use an accredited representative (check at https://www.va.gov/get-help-from-accredited-representative/find-rep). Never sign a blank form or a contract that pays a company a cut of benefits.
- **If a call or message looks off:** hang up and call VA on a number from VA.gov. VA benefit scam line: 833-388-7233 (24/7).

## 11. "Boss" or coworker emailing for gift cards
Singapore Police, Dec 2, 2026: https://www.police.gov.sg/media-hub/news/2026/12/20261202_police_advisory_on_business_email_compromise_scams. An email from a "boss" or coworker asking you to buy gift cards with your own money and send the codes (promising to pay you back) is a scam. Check by calling or texting that person on a number you already have. Look for a sender address with slightly wrong spelling.

## 12. Repeated voicemails about loans you never applied for
AARP Fraud Watch Network, Dec 14, 2026 (via Detroit Free Press): https://www.freep.com/story/money/personal-finance/susan-tompor/2026/12/14/loan-scams-voicemail-phones-aarp-warning/93160511007/. Many voicemails a day about a "loan update" or a "preapproved" loan you never applied for, pressing you to call back now, are a red flag. Don't call back and don't call any number offered to "opt out". Never pay a fee to guarantee a loan or share your SSN or bank details. Log the caller-ID number and any call-back number from the voicemail (see `spam-evidence-log`), and report both to the FTC at https://reportfraud.ftc.gov or the FCC.
