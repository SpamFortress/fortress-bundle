Verified tool and data bundle for the Phone Fortress and Email Fortress bots.

The 1.2.22 tools package is `fortress-bundle-1.2.22.tar` on the `v1.2.22` tag (after the owner tags it). It is the 1.2.21 bundle plus three additions from the Dec 17 marketplace scout: spotting when a company sells support-call recordings for AI training and drafting the opt-out, closing old accounts only with proof, and a warning about repeated loan-offer voicemails. The numbered list below says what changed. Before installing anything, the bots check its SHA-256 fingerprint:

```
34c3398abd1338924dbaea81ea5804f48e933e7d7dabe51c3c05174529c3eef4  fortress-bundle-1.2.22.tar
```

What's new in 1.2.22:

1. **Opt out when a company sells support-call recordings for AI training.** Some companies' privacy notices now say they sell recordings of customer-support calls to AI model developers. Email Fortress now spots that wording, points you to the company's own opt-out, and drafts the opt-out request for you to review and submit yourself. It never submits for you. [Uber's privacy notice](https://www.uber.com/legal/en/document/?name=privacy-notice), updated Dec 4, 2026, is a real example.
2. **Closing old accounts, with proof.** For an account you want gone, Email Fortress finds the site's own deletion steps, warns you what closing it could lose, and marks the account closed only once there's proof, such as a confirmation email. It only guides you: it never signs in or deletes anything for you.
3. **Repeated voicemails about loans you never applied for.** Voicemails that keep coming about a "loan update" or a loan you never applied for, pushing you to call back now, are a scam sign. Phone Fortress now tells you not to call back and not to call any "opt out" number, and to log and report both the caller-ID number and any call-back number in the voicemail. [AARP's warning, via the Detroit Free Press](https://www.freep.com/story/money/personal-finance/susan-tompor/2026/12/14/loan-scams-voicemail-phones-aarp-warning/93160511007/)

The 1.2.21 package remains on the `v1.2.21` tag, unchanged. It is the 1.2.20 bundle plus one fix: the Email setup skill was trimmed to fit the size limit for a skill, with no behavior change. The numbered list below says what changed. Before installing anything, the bots check its SHA-256 fingerprint:

```
7548bf6ad22f3c3c021181b4e7ce2e00d50e10f142e185ff6bb861f5444eba29  fortress-bundle-1.2.21.tar
```

What's new in 1.2.21:

1. **Email setup skill trimmed to fit the size limit.** The Email Fortress setup skill was over the size limit for a skill, so it was shortened to fit. It works the same as before: every setup step, choice and safety rule is kept. The details for the five quiet checks (their ids, names, schedules and exact prompts) now live in the bundled quiet-checks guide, which setup reads when it creates them.

The 1.2.20 package remains on the `v1.2.20` tag, unchanged. It is the 1.2.19 bundle plus new scam warnings (Amazon, Gmail's outside-account changes, fake "Allow access" screens, fake FBI recovery contacts, veterans' benefit scams, home warranty letters, carrier phone offers, QR-code letters, "boss" gift-card emails), a practice scam example, a video-call tip, an optional monthly blocked-call check and small setup fixes. The numbered list below says what changed. Before installing anything, the bots check its SHA-256 fingerprint:

```
3ecb48bec25bc8c98da1a605f55454abc46cee488e7923e2fae132adfcc5166e  fortress-bundle-1.2.20.tar
```

What's new in 1.2.20:

1. **Spot Amazon scams.** Real Amazon never asks for your password, a one-time code, gift cards or payment by phone, text or email, so Fortress now flags fake "your order", "Prime" and "refund" messages and tells you to check Your Orders yourself. [Amazon's scam tips](https://www.aboutamazon.com/news/retail/how-to-avoid-amazon-scams)
2. **A video call isn't proof of who someone is.** Scammers can fake a face and a voice live on video, so hang up, call back on a number you already have, and ask for your family safe word. [Google's scam advisory](https://blog.google/innovation-and-ai/technology/safety-security/fraud-scams-advisory-december-2026/)
3. **Practice scam example, only when you ask.** Fortress writes the kind of message a scammer could send you, using only what it already knows, and shows the fix for each detail. It's labeled as practice and never saved.
4. **Optional monthly look at blocked calls.** Fortress can walk you through your iPhone's Unknown Callers list and your carrier's blocked calls so real callers, like your pharmacy or doctor, don't get missed. [Apple's guide](https://support.apple.com/en-us/111106)
5. **Gmail is ending support for outside accounts.** Gmail is dropping Gmailify and POP fetching, and in January 2027 "Send mail as" for Yahoo, Outlook and similar addresses, so mail from those accounts loses Gmail's spam filter. Fortress now tells you to set up forwarding and tighten the original provider. [Google's notice](https://support.google.com/mail/answer/16604719)
6. **Fake "Allow access" screens.** A real Google or Microsoft screen can give a scammer's app access to your mail, and changing your password won't take it back. Fortress now shows how to remove the app. [FBI warning](https://www.ic3.gov/PSA/2026/PSA260901)
7. **Fake FBI "we'll recover your money" contacts.** The FBI's IC3 never contacts you by phone, email or social media and never charges to recover money. Fortress now flags these contacts and fake IC3 videos and sites. [FBI warning](https://www.ic3.gov/PSA/2026/PSA260720)
8. **Scams aimed at veterans.** Look-alike VA phone numbers, fake veterans grant ads and "Veterans Savings Program" postcards are scams, and VA never charges a fee to apply. [FTC alert](https://consumer.ftc.gov/consumer-alerts/2026/11/three-new-tactics-scammers-use-go-after-va-benefits)
9. **Fake "final notice" home warranty letters.** Some are made to look like they come from your mortgage or utility company. Fortress tells you to call that company on a number you already have. [FTC alert](https://consumer.ftc.gov/consumer-alerts/2026/12/home-warranty-letter-may-not-be-what-it-seems)
10. **Fake carrier phone offers.** A caller posing as your carrier has you order a "free" phone, then asks you to "return" it to their address. Fortress now warns about it, with a Canada note. [Canadian Anti-Fraud Centre](https://antifraudcentre-centreantifraude.ca/features-vedette/2021/11/holiday-fetes-eng.htm)
11. **Mailed QR-code letters.** Letters posing as a crypto wallet maker ask you to scan a QR code and enter your recovery phrase, and no real company asks for that. [Ledger's warning](https://support.ledger.com/article/physical-mail-phishing-scam)
12. **A "boss" emailing for gift cards.** An email from a "boss" or coworker asking you to buy gift cards and send the codes is a scam, so check by calling them on a number you already have. [Singapore Police advisory](https://www.police.gov.sg/media-hub/news/2026/12/20261202_police_advisory_on_business_email_compromise_scams)
13. **Setup polish.** The first hello is a plain "Let's get you set up", and Email Fortress's weekly check is now named "Enforced unsubscribe recheck".

The 1.2.19 package remains on the `v1.2.19` tag, unchanged. It is the 1.2.18 bundle plus honest setup buttons for both lanes: "(recommended)" only on real defaults that need no hunting in settings (never on check-ins or questions about the owner's own facts), setup resumes after a pairing message, routines are created with their exact slug ids, and the updater's skill readback ignores YAML folding of the frontmatter. Before installing anything, the bots check its SHA-256 fingerprint:

```
d49a18d091a637fcd2b4601d7212fd7c826bb445a8967931eb2f91f665ce01c4  fortress-bundle-1.2.19.tar
```

The 1.2.18 package remains on the `v1.2.18` tag, unchanged. It is the 1.2.17 bundle plus first-run setup fixes for both lanes: one widget per turn with a "(recommended)" option, the time zone asked first, routines created by the start guide only after the owner turns them on, a pinned-version check after install, and shared-skill staleness detection. Before installing anything, the bots check its SHA-256 fingerprint:

```
7aae372509be5323f5f237543994e47da08457289a308b7e794c6e297f5645c1  fortress-bundle-1.2.18.tar
```

The 1.2.17 package remains on the `v1.2.17` tag, unchanged. It is the 1.2.16 bundle plus a first-run setup fix: the Email Fortress start guide now sends its short why widget first, confirms every step by widget, asks the time zone before any routine, and labels the preferred option "(recommended)" (plus the matching Phone Fortress pairing change). Before installing anything, the bots check its SHA-256 fingerprint:

```
47d7caf7263b0b65f7866870b8159344fc22a87431a7da0c36eab8514269449d  fortress-bundle-1.2.17.tar
```

The 1.2.16 package remains on the `v1.2.16` tag, unchanged. It is the 1.2.15 bundle plus a full update feed: Apply now carries every file that changed since 1.2.11 (helpers, playbooks and data), checked against this release's bundle manifest, and an older updater finishes the new files through the 1.2.16 helper it installs. Before installing anything, the bots check its SHA-256 fingerprint:

```
dc6b3a8693f7cb4c23c6e11fb96fd410e3369d1a95d59acd90885424bda90a0d  fortress-bundle-1.2.16.tar
```

The 1.2.15 package remains on the `v1.2.15` tag, unchanged. It is the 1.2.14 bundle plus an Android December 2026 update section, an Android 17 coaching line in the gift-card pack, a terms-change deadline check, an optional follow-up check after an approved site report, a per-site confirmation-inbox tag and plain "did it work" counts for people-search opt-outs, a show-the-list-then-wait rule before newsletter unsubscribes, and a generic owner-defined leave-alone tag for people-search listings (the shared pack does not ship family labels or an owner's private list). Before installing anything, the bots check its SHA-256 fingerprint:

```
21b84f4ad0022d7ee5d8ada6b272c705e9aaeaf41ab70a82a9200981f4b5995a  fortress-bundle-1.2.15.tar
```

The update feeds (`feed/phone.json`, `feed/email.json`) are built by `release-tools/fortress_feed.py build` and gated by `release-tools/fortress_feed.py check`, which fails if any file that changed since `from_min` is missing from a feed.

The 1.2.14 package remains on the `v1.2.14` tag, unchanged:

```
c166daa7d620882040c64ae5df6b8d699449c22b8c01a6f08d6af611d65bb8ec  fortress-bundle-1.2.14.tar
```

The 1.2.13 package remains on the `v1.2.13` tag, unchanged:

```
7d1db617b5bf8fff25d1abaac18341f3ab39cc584c70106239ce80fc75927799  fortress-bundle-1.2.13.tar
```

The 1.2.12 package remains on the `v1.2.12` tag, unchanged:

```
1e0f2994d8d8a81beacf5f42f9f6be62ae6ef4ee4545ecae220198355124e0bf  fortress-bundle-1.2.12.tar
```

The 1.2.11 package remains on the `v1.2.11` tag, unchanged:

```
f9c00fb54f8acec18a0a4da2a1827e8310a3b0113ee2bb5bb61f383e2382e520  fortress-bundle-1.2.11.tar
```

The 1.2.10 package remains on the `v1.2.10` tag, unchanged:

```
227e282de94ac95fec02226f456f30e3d96e3377676b5207e22c55e8d9ef0af6  fortress-bundle-1.2.10.tar
```

The original 1.2.0 package remains on the `v1.2.0` tag, unchanged:

```
b2a27454907424bd135e7dee4b740a202240c474bf271850d2fa738c59617573  fortress-bundle-1.2.0.tar
```

If the file doesn't match, isn't found, or redirects anywhere, the installer refuses it and installs nothing. Released versions are never changed. A new version gets a new file and a new tag.
