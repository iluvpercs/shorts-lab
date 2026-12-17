# Research: hooks, titles, formats and first-frame patterns — 17 Dec 2026

**Agent:** R3 (research). **Scope:** what is landing in tech Shorts right now; what Geeky Dork Tech has and has not used in `scripts-text/001–072`; how to make scripts 073–092 more "fire" without touching the pipeline.
**Data basis:** (a) fresh snapshot of YouTube's Shorts search shelf, en-US, 17 Dec 2026 — 33 queries (~32 usable, ~850 Shorts rows with title, view count, age and video ID); (b) Google News RSS headline scan, 17 Dec 2026; (c) the repo's own `scripts-text/`, `ideas/` and `data/`.
**Caveats (read first):** view counts are YouTube's rounded display numbers ("356 thousand views"), not channel-normalised outliers. A 2M-view Short from a 5M-sub channel and a 34K-view Short from a 1K-sub channel look the same in this data. Treat the snapshot as *topic/title demand signals*, not proof of what will break out for us. Where a signal rests on one video, a very new upload, or a tiny view count, it is labelled **(weak)**.

---

## 0. TL;DR

1. Our first 72 titles lean hard on five moves: "Your X is lying / wrong", "…Fix It", "Stop / Never / Turn Off", "Hidden / Free", and numbered listicles. Those are proven for us, but 072 videos of the same five moves is a pattern the audience (and the algorithm's dedupe) can see.
2. The biggest unused hook in the niche right now is **"It's Over For [big-name thing]"** — a replacement/reveal frame. Zero of our 72 titles use it; the reference Short (`mYyt-XsXENU`) went from 310K to 356K views between 16 and 17 Dec.
3. Second unused hook: **"Don't [habit]. Do this instead."** — an explicit wrong-way/right-way pivot in the first two sentences.
4. Third: **episodic numbered mistakes** ("PC Build Mistakes #2: …"). One channel's plain "PC Building Mistakes" is at 2M views / 2 weeks, and its `#2` sequel is already at 20K / 2 days.
5. USB-C / cables / connectors / "what's inside the plug" is the hottest hardware vein this week (5.1M, 1.9M, 295K, and several new uploads in the last 24h). We have USB colours (004, 053) and HDMI (054) but no teardown-by-drawing.
6. It is 17 Dec. **"Just got a new [phone/laptop/PC]? Change these settings first"** is the one seasonal play that fits our format and the "settings you should change" wave (iPhone 18 settings Shorts at 770K–1M views).
7. All visual experiments below are text/theme/script-level only (`#title`, `#counter`, `#theme`, `#palette`, beat order). No renderer edits needed.

---

## 1. What we already use (001–072)

Counted from the `#title:` line of every script in `scripts-text/` (a title can hit more than one row).

| Hook style | Count (001–052 / 053–072) | Our examples |
|---|---|---|
| Free / without paying / built-in alternative | 13 / 3 | 015 Photoshop Is Optional, 024 Old Android → Stream Deck, 030 iPhone Photos Without Paying, 060 Best Free Antivirus Is Already Installed |
| Accusation: "Your X is lying / wrong / isn't what you think" | 5 / 3 | 004 USB Cable Is Lying, 007 Your Drive Is Full (Not Your Files), 038 Battery Is Lying About 0%, 040 Stuck at 60Hz, 041 Task Manager Lies; 053 USB Ports Are Lying, 058 SSD Is Dying, 066 Monitor Colors Are Wrong |
| Problem → "Fix It" / error / symptom / "not what you think" | 7 / 3 | 006, 008, 027 CPU Fan Error, 028 Ethernet No Internet, 040, 052 10-Second Fix; 063 Slow Wi-Fi? Try These $5 Fixes, 066 Fix in 2 Minutes, 070 Backup Is Not What You Think |
| Stop / Never / Turn Off | 5 / 3 | 011 Turn Off Windows Ads, 012 Stop Dragging Windows, 018 Never Put Your Router In These 3 Spots, 036 Stop Copying Gaming PCs, 047 Turn Off This Phone Setting; 054 Wrong HDMI Cable, 059 Phone Camera Settings to Turn Off, 065 Stop Buying Prebuilt PCs |
| Hidden / off by default / "forgotten" / "already installed" | 4 / 3 | 002 Tool Microsoft Hid, 009 God Mode, 010 Clipboard History Off By Default, 037 5 Hidden Windows 11 Powers; 055 Windows Key Shortcut Everyone Forgets, 060 Best Free Antivirus Is Already Installed, 064 Best Hidden Feature |
| Numbered listicle (title starts with a number or "N …") | 10 / 4 | 005 / 013 / 014 Wish I Knew, 033 540 Tools - 5 Worth Using, 035 3 Mistakes, 044 5 Command Prompt Fixes, 046 3 Shortcuts; 059 3 Phone Camera Settings, 067 3 Numbers, 071 3 Settings, 072 30 Seconds |
| "Why X beats Y" / "X vs Y" | 6 / 0 | 019 $5 Ethernet Beats WiFi, 020 2.4GHz vs 5GHz, 031 Win11 vs XP, 034 $15 vs $150 USB stick, 042, 043 SSD vs HDD |
| Plain "How to …" | 1 / 2 | 029 Android Apps on Windows; 069 Test If Internet Is Throttled, 072 Check Battery Health |
| Question mark in title | 3 / 1 | 023, 027, 028 ; 063 (Slow Wi-Fi? Try These $5 Fixes First) |
| Narrative / series / experiment | 1 / 0 | 003 Building a $1,500 PC With YouTube Money (Day 1 only; never followed up) |

**Gaps after 072 (the basis for sections 3–5):**

- No **"It's Over For [big name]"** replacement frame.
- No **"Don't X. Do this instead."** imperative pivot.
- No **episodic numbered series** ("Mistakes #2", "Settings #3") that trains return viewing.
- No **"What's inside [cable / charger / plug]"** teardown-by-drawing.
- Only one **"Why does my [thing] do that?"** everyday-mystery title (056), and no **"Why does Wi-Fi die in the next room / why do USB plugs only fit one way"**-style physics-of-your-desk hook.
- No **new-device setup** framing timed to the holidays ("Just unboxed a new phone / laptop / PC?").
- **"How to speed up your [device]"** — the most literal searchable phrase in the niche — is unused; our slow-PC coverage is framed as "is clogged / startup apps / 5-minute reset".
- **AI subscription cost anchor** ("You're paying $20/month for this. It's built in.") only appears as "free AI" (022, 023, 067); no explicit price-vs-free frame with a number.
- 003 is our only narrative series and it was never continued.

---

## 2. What is landing on Shorts right now (17 Dec 2026 snapshot)

All rows are Shorts that appeared in YouTube's Shorts shelf for the query given. Views and age are as displayed on 17 Dec 2026. Links: `https://youtube.com/shorts/<id>`.

| Pattern | Evidence (title, views, age, id) | Read |
|---|---|---|
| **"It's over for [incumbent]"** | It's Actually Over For File Explorer!! 😬 (356K, 4 days, `mYyt-XsXENU`) | Same video was 310K in the 16 Dec scan; a small channel (The Diff, 1.6K subs) — the strongest single outlier we have, and the frame is a *replacement verdict*, not a how-to. |
| **Mistakes, numbered** | PC Building Mistakes (2M, 2 weeks, `ht1QICwijw0`); Your RAM might be in the wrong slots \| PC Build Mistakes #2 (20K, 2 days, `a6gnSoJ025I`); Never Clean Your PC Like This 😱 (46K, 1 month, `lk0Sf3FICDE`); 5 First-Time PC Builder Mistakes That Cost You Thousands (2.3K, 7 days); 7 PC buying mistakes: #1 and #2 (Part 1/5) (1K, 10 hours) | "Mistake" titles are abundant and the sequel-label format is being copied in the last 48h. |
| **"Don't X. Do this instead."** | Don't vacuum your PC. Do this instead (11K, 1 day, `LhOh6Jp1B7k`); Don't Buy USB Drive⚠️ Try this..👌 (674K, 1 month, `73TyaCoCJVY`) | Short, imperative, tells the viewer they are about to damage something. |
| **Your [object] has a secret / hidden [thing]** | Your Windows Key Has Hidden Secrets! 🤫 (3.3M, 1 month, `SDFaaaRGb9A`); Your TV Has Hidden Features You Never Knew About! (7.5M, 1 month, `bPqaUfIijRA`); Your Phone's Hidden Spy! Turn Off! (34K, 3 days, `w6IdDK6UEnQ`) | One object the viewer is holding or sitting in front of; "your" + named physical object. Note the TV one is from "hidden features" (car/TV/house-style) channels, so the genre is broader than tech. |
| **Everyday mystery: "Why does …?"** | Every SSD Has Storage You Can't Use (358K, 2 weeks, `25of2ZJ56KE`); Why Do USB Plugs Only Fit One Way? (13K, 13 hours, `idRhSefRjCg`); Why Your USB-C Cable Is 80× Slower (Inside the Plug) (1.2K, 3 hours, `v1Ei-Us8ovc`, **weak — 3h old**); Why Does Wi-Fi Die in the Next Room? (1.1K, 3h, `on1GfCFGDC4`, **weak**); Why Your Wi-Fi Dies in the Next Room (687 views, 18h, `CdUtpEfKrdM`, **weak**); You Blame Your Wi-Fi When Apps Stop Working (34 views, 1 day, `Fh62fdFt5Do`, **weak**); Full Wi-Fi bars but slow internet? Here's why (103 views, 19h, **weak**); What If Your Wi-Fi Got 2× Slower Every 2 Seconds? (3.7K, 8h, `1-MVvcms3wU`, **weak**); Your Phone Battery Gets Worse (676 views, 1h, **weak**) | Several channels independently posted the same "Wi-Fi dies in the next room" question within 24h — that is usually a sign of a circulating hook, not yet of a winner. The proven version is "Every SSD Has Storage You Can't Use". |
| **"What's inside / inside the plug"** | What's Inside Apple's $129 Usb-C Cable? (1.9M, 2 days, `_XyHaasHs7M`); USB Colors Actually Matter! (5.1M, 1 month, `rBmcemHrqB4`); USB A to C is Better??? (295K, 2 weeks, `-PEiDV9cCU0`); Turn Windows 11 into THIS ⚡ (Only 8MB) (1.1K, 12h, **weak**) | Cable/connector content is on a run. Prices in the title ($129) do work. Our 053/054 are in this lane but neither is a "what's inside" reveal. |
| **Settings to change on a [new device]** | Change These Settings on Your iPhone 18 Pro (1M, 2 months, `M9jE3WEnME0`); iPhone 18 Settings You NEED To Change! (770K, 2 months, `ixDTGft0xi4`); 5 iPhone settings you MUST change! (161K, 4 weeks, `NDUS83cvBCg`); Annoying Windows Settings to Disable (243K, 2 months, `xOdrDXkhYd8`); Change These 5 GTA 6 Settings FIRST (250K, 3 weeks, `ycCJ6856zgU`); You Need To Change These PS5 Settings Right Now! (178K, 1 month, `CHSa-XFShHw`) | Device-specific, "right now / first" urgency. iPhone 18 and GTA 6 are 2026 device/launch names; the format outlives the names. Several fresh low-view copies of "3 Android settings" (51–1.4K, last 13h) show it is being spammed — **differentiate with our drawn demo, not more generic lists.** |
| **Plain "How to speed up your …"** | How to Speed up Your Laptop (4.1M, 3 weeks, `UJBtWEfHlro`); Laptop Tricks 99% People Don't Know (214K, 1 month, `6RvbxAUVmIE`); Your laptop is slow because of THIS (5 free fixes) (1.5K, 3 weeks, `07ERf7y9B5k`, **weak**) | The boring searchable phrase still has the highest ceiling in the whole snapshot. |
| **Old device → new job** | Turn your old laptop into a router (42K, 2 days, `TD4q6_YxVUw`); (ours: 024 Old Android → Stream Deck, 062 Old Phone → Webcam) | Still working; we already moved on 062. |
| **Phone ads / privacy switch-off** | 📱 PHONE ADS PROBLEM SOLVE! 😱 (6M, 3 weeks, `elFhyz9cuyQ`); How to Turn Off Google Ads on Android (512K, 2 months, `QiZNqIm5Vjw`); Turn OFF These 3 Google Settings! (8.4K, 1 day, `jS2ylaYkERo`) | Massive demand, mostly low-production-value uploads. Our 047 (ad ID) and 059 (camera settings) are in this lane; an "ad-free / spy-free phone in 3 switches" angle is still open. |
| **AI tools listicle** | Top 5 AI Tools 2026! (481K, 13 days, `_rorfzKZInY`); Biggest AI Tools You NEED to Know! (152K, 2 days, `x_dgVb9g-xg`); Stop Using the Wrong AI Tool! (24K, 3 days, `KLoJbMwcv0s`); ChatGPT tricks (196K, 2 weeks, `4R6Em3yAhR0`); Paid vs free: top AI tools and their free alternatives (2.6K, 2 months, **weak**) | Generic AI listicles work but are crowded and undifferentiated; "free alternative to a paid AI" has demand but no clear breakout in our snapshot. |
| **Hardware comparison** | SIM Router vs AirFiber – Which Is Actually Worth Buying? (2.1M, 10 days, `cJ_PUvVJi4I`); HDD vs SSD vs NVMe (626K, 1 month, `2upEPSSCmSo`); How One Tiny Chip Becomes a $3,000 Gaming PC (227K, 1 day, `vorUcT6KQyo`) | "Which is actually worth it" as a question, and price-anchored explainers, hold up. |
| **POV / meme / relatable (weak for us)** | POV: When Wi-Fi Stops Working (7.6K, 19h, `5kkGpFUr0bc`); Charging Old Smartphones Be Like… (309K, 2 weeks, `9G8ZWMkJzuU`); What 47 Chrome Tabs Do to Your PC (209 views, 18 min, `ezSG-xMtUIs`); 😂 Why Wives and Wi-Fi Are Identical (23K, 17h) | Meme framing shows up, but the tech-education wins in this snapshot are not meme-framed. Low priority for a faceless explainer channel. |
| **"Tech myths" as a title** | 6 LIES ABOUT TECHNOLOGY YOU STILL BELIEVE (1K, 4h); 5 TECH MYTHS BUSTED (1.1K, 2 days); 3 Tech Myths You Still Believe (75 views, 4 days); all **weak** | Dozens of near-identical uploads in the last 4 days, all tiny. The word "myth" does not appear to be doing the work; the specific belief does (e.g. 051 "You're Charging Your Phone Wrong"). |
| **Throttle / speed test** | (ours) 069 How to Test If Your Internet Is Being Throttled | No strong direct comparator surfaced in the 29 queries; treat as our own bet. |

**Policy / platform weather (Google News headlines, Jun–Dec 2026 — context, not hook data):**

- Mashable, 21 Jul 2026 — "YouTube reveals which AI slop videos can't make money".
- Tech Times, 15 Jul 2026 — "YouTube Wiped 35M Subscribers Over AI Slop: Now It's Judging Your Taste".
- Yahoo Tech, 18 Jun 2026 — "Faceless creators are becoming collateral damage in YouTube's AI cleanup".
- HackerNoon, 13 Sep 2026 — "YouTube's AI Slop Crackdown Can't Tell a Directed AI Film From a Bot Farm".
- Backstage, 4 Dec 2026 — "Saving Face? How to Build a Successful Faceless Content Career".
- Knup.com, 29 Nov 2026 — "Can You Use an AI Voice on YouTube".
- ContentGrip, 4 Nov 2026 — "Faceless YouTube income claims face a data reality check".

Read: the platform is actively tightening on mass-produced faceless/AI-voice content **(weak signal for us — headlines only, not policy text)**. Our hand-drawn stickman, stock-photo collages, original scripts and TTS voice are a middle case, not obvious slop. Practical takeaway: keep the scripts specific, original and human-written; do not add more automation cosmetics; do not copy trending titles word-for-word.

---

## 3. Hook / title templates (14)

Format for each: **template → why it works → examples for us → evidence → status in our library.** Keep titles under ~60 characters so the theme's title tile wraps cleanly (themes already wrap the `#title` text).

### T1. "It's Over For [Incumbent]" — replacement verdict
- **Why it works:** It is a verdict, not a tip. The viewer has to know *what* replaced the thing they rely on. Curiosity + threat + implied free alternative in four words.
- **Examples for us:** "It's Over For Windows Search" (Everything, 006 follow-up) · "It's Over For Paid PDF Editors" · "It's Over For Antivirus Add-Ons" (Defender, 060 follow-up) · "It's Over For $20 AI Subscriptions" · "It's Over For USB Sticks" (old laptop/phone → transfer).
- **Evidence:** It's Actually Over For File Explorer!! — 356K views, 4 days, 1.6K-sub channel (`mYyt-XsXENU`).
- **Status:** **NEW — never used.** Closest existing: 006 "Windows Search Is Broken - Fix It", 015 "Photoshop Is Optional".

### T2. "Don't [Habit]. Do This Instead." — wrong-way/right-way pivot
- **Why it works:** Names a habit the viewer probably has, implies immediate loss, promises the fix in the next sentence. The first two spoken sentences do the same job as the title.
- **Examples for us:** "Don't Shut Down Your PC. Do This Instead." · "Don't Vacuum Your PC. Do This Instead." · "Don't Delete Files to Free Up Space. Do This." · "Don't Charge Your Phone to 100%. Do This Instead." · "Don't Buy a Cheap HDMI Cable. Do This Instead."
- **Evidence:** Don't vacuum your PC. Do this instead (11K, 1 day, `LhOh6Jp1B7k`); Don't Buy USB Drive⚠️ Try this..👌 (674K, 1 month, `73TyaCoCJVY`); Never Clean Your PC Like This (46K, 1 month, `lk0Sf3FICDE`).
- **Status:** **PARTIAL.** We have "Never put your router in these 3 spots" (018) and "Stop using the wrong HDMI cable" (054) / "Stop buying prebuilt PCs…" (065), but never the "Do this instead" payoff clause in the title or as the spoken beat-2 pivot.

### T3. "Why Does [Everyday Annoyance] Happen?" — mystery of your own desk
- **Why it works:** The viewer has lived the symptom but never heard the explanation. The answer is the reward, so retention holds through the explanation beat.
- **Examples for us:** "Why Wi-Fi Dies in the Next Room" (056 follow-up, different beat: walls) · "Why Your Charger Gets Hot" · "Why USB-C Plugs Only Fit One Way" (USB-C version of `idRhSefRjCg`) · "Why Your Phone Slows Down at 20%" · "Why Your Laptop Fan Screams on Plug-In".
- **Evidence:** Every SSD Has Storage You Can't Use (358K, 2 weeks, `25of2ZJ56KE`); Why Do USB Plugs Only Fit One Way? (13K, 13h, `idRhSefRjCg`); a cluster of same-titled "Wi-Fi dies in the next room" uploads in the last 24h (all small — **trend forming, not yet proven**); This is How Wi-Fi Signal Works (2.7M, 2 months, `0uc3_k-j_aU`).
- **Status:** **PARTIAL.** 056 uses it ("Why Your Wi-Fi Drops at Night"), 061 ("Why Your Laptop Fan Is Always Loud") is close. No physical/inside-the-object version yet.

### T4. "What's Inside [Expensive / Everyday Thing]?"
- **Why it works:** Teardown curiosity without a teardown budget; a stickman X-ray drawing is a legitimate visual answer. A price in the title adds contrast.
- **Examples for us:** "What's Inside a $129 USB-C Cable?" (compare with the $5 one) · "What's Inside a 'Gaming' HDMI Cable?" · "Inside a 5 GB AI Model — It's Just Numbers" · "What's Inside Your Charger Brick" · "Inside a Fake 2TB USB Drive" (ties to 034).
- **Evidence:** What's Inside Apple's $129 Usb-C Cable? (1.9M, 2 days, `_XyHaasHs7M`); USB Colors Actually Matter! (5.1M, 1 month, `rBmcemHrqB4`); USB A to C is Better??? (295K, 2 weeks, `-PEiDV9cCU0`).
- **Status:** **NEW.** 053 (port colours) and 054 (HDMI) are adjacent but are "which one to use", not "what's inside".

### T5. "Your [Object] Has a Hidden Secret" — single-object reveal
- **Why it works:** "Your" + a physical object in front of the viewer, narrowed to one secret. Unlike a "5 hidden tools" listicle, there is one thing to wait for.
- **Examples for us:** "Your Phone Has a Hidden Scanner" · "Your Router Has a Hidden Guest Network" (042 follow-up) · "Your Monitor Has a Hidden Menu" · "Your Keyboard Has a Secret Layer" · "Your TV's USB Port Is a Secret Weapon".
- **Evidence:** Your Windows Key Has Hidden Secrets! (3.3M, 1 month, `SDFaaaRGb9A`); Your TV Has Hidden Features You Never Knew About! (7.5M, 1 month, `bPqaUfIijRA`); Your Phone's Hidden Spy! Turn Off! (34K, 3 days, `w6IdDK6UEnQ`).
- **Status:** **PARTIAL.** 055 (Windows key shortcut) and 064 (hidden multitasking feature) are close; no phone / TV / monitor / keyboard version.

### T6. "Just Got a New [Device]? Change These Settings First"
- **Why it works:** A new-device owner is the highest-intent viewer in tech content; "first" creates order and urgency; device names (iPhone 18, GTA 6, PS5, Windows 26H2) ride launches while the format survives them.
- **Examples for us:** "New Phone? Change These 5 Settings First" · "New Laptop? Turn These 4 Things Off First" · "New Router? 3 Settings Before You Connect Anything" (071 exists — reframe as "New Router? Do This First") · "New PC? 4 Things to Do Before Installing Anything" · "New iPhone? Turn These Off First".
- **Evidence:** Change These Settings on Your iPhone 18 Pro (1M, 2 months, `M9jE3WEnME0`); iPhone 18 Settings You NEED To Change! (770K, `ixDTGft0xi4`); 5 iPhone settings you MUST change! (161K, 4 weeks, `NDUS83cvBCg`); Annoying Windows Settings to Disable (243K, `xOdrDXkhYd8`); Change These 5 GTA 6 Settings FIRST (250K, 3 weeks, `ycCJ6856zgU`).
- **Status:** **PARTIAL.** 059 (phone camera settings), 071 (new-router settings), 059-adjacent only. No "new phone / new laptop / new PC" setup title and nothing explicitly timed to the holidays.

### T7. "[Topic] Mistakes #N: [Specific Mistake]" — episodic numbered series
- **Why it works:** The number says "there is a series"; the specific mistake says "this one is about me". Cheap to produce, builds a reason to return, and gives the `#counter` a natural job ("MISTAKE 2/5" or "MISTAKE 1/3").
- **Examples for us:** "PC Build Mistake #2: Your RAM Is in the Wrong Slots" · "Laptop Mistake #1: Never Block This Vent" · "Phone Charging Mistake #3: The Case" · "Wi-Fi Mistake #2: The Router's Second Password".
- **Evidence:** PC Building Mistakes (2M, 2 weeks, `ht1QICwijw0`); Your RAM might be in the wrong slots | PC Build Mistakes #2 (20K, 2 days, `a6gnSoJ025I`); 7 PC buying mistakes: #1 and #2 (Part 1/5) (1K, 10h, **weak — new channel**). Two different channels are already running the numbered format within the last 48h.
- **Status:** **NEW.** 025 / 035 / 036 / 065 are single "mistakes" videos without a series label.

### T8. "How to Speed Up Your [Slow Thing]" — the plain searchable promise
- **Why it works:** Exact-match search intent, zero cleverness, huge ceiling. Our channel has almost no plain how-to titles, so this is also a keyword gap.
- **Examples for us:** "How to Speed Up Your Laptop (Without Buying RAM)" · "How to Speed Up Your Phone in 60 Seconds" · "How to Speed Up a Slow Router" · "How to Speed Up Windows Without New Hardware".
- **Evidence:** How to Speed up Your Laptop (4.1M, 3 weeks, `UJBtWEfHlro`); Laptop Tricks 99% People Don't Know (214K, 1 month, `6RvbxAUVmIE`).
- **Status:** **NEW for the exact phrase.** Our slow-PC videos are framed as "Startup Apps Are Slowing Your PC" (001), "Your PC Isn't Old - It's Clogged" (017), "Your Drive Is Full" (007).

### T9. "Turn Your Old [Device] Into a [Free Useful Thing]" — second-life upgrade
- **Why it works:** The asset is already in a drawer; the payoff feels like found money; a repeatable series ("Old Phone → webcam / mic / security cam / dashcam / speaker").
- **Examples for us:** "Turn Your Old Phone into a Free Security Camera" · "Turn an Old Laptop into a Free Second Screen" · "Turn Your Old Phone into a PC Mic" · "Turn an Old Router into a Free Wi-Fi Extender".
- **Evidence:** Turn your old laptop into a router (42K, 2 days, `TD4q6_YxVUw`); our own 024 (62.4K views on a 1.6K-sub channel at the 16 Dec scan); 062 (Old Phone → Webcam) is already queued.
- **Status:** **USED, under-exploited.** 024 and 062 only; no laptop / router / mic variants.

### T10. "[X] vs [Y]: Which Is Actually Worth It?" — price-tagged comparison
- **Why it works:** "Actually worth it" invites the viewer to check their own purchase; a price in the title ("$5", "$129") makes the comparison concrete instead of abstract.
- **Examples for us:** "$15 Router vs $150 Router: Which Is Actually Worth It?" · "Refurb Laptop vs New Laptop: Which Is Actually Worth It?" · "$20 USB-C Cable vs $5 Cable" · "Cloud AI vs Local AI: Which Is Actually Worth It?" (follow-up to 022/023).
- **Evidence:** SIM Router vs AirFiber – Which Is Actually Worth Buying? (2.1M, 10 days, `cJ_PUvVJi4I`); HDD vs SSD vs NVMe (626K, 1 month, `2upEPSSCmSo`); USB A to C is Better??? (295K, 2 weeks, `-PEiDV9cCU0`).
- **Status:** **USED but never as a question.** 019, 020, 031, 034, 042, 043 are all flat statements.

### T11. "Stop Paying for [X]. [Free Thing] Does It." — price anchor vs free
- **Why it works:** Turns "free tool" from a discovery into a monthly saving with a number attached. Strongest when the paid thing is a subscription the viewer already resents.
- **Examples for us:** "Stop Paying $20/Month for AI. Run It Locally." · "Stop Paying for Cloud Storage. Use This Drive." · "Stop Paying for PDF Tools. Windows Does It." · "Stop Paying for Antivirus. Defender Is Already There." (060 — currently titled "The Best Free Antivirus Is Already Installed", softer).
- **Evidence:** Stop Using the Wrong AI Tool! (24K, 3 days, `KLoJbMwcv0s`); Stop Paying for AI! Top Free Alternatives (17K, 2 months); Biggest AI Tools You NEED to Know! (152K, 2 days, `x_dgVb9g-xg`). **Mixed/weak:** a "Paid vs free: top AI tools" Short only reached 2.6K and a "5 Free AI Tools That Replace Paid Apps" upload showed 3 views — the frame helps only if the paid alternative is named and priced.
- **Status:** **PARTIAL.** 015 / 023 / 067 sell "free", not "stop paying $X".

### T12. "Symptom, Symptom, Symptom — It's Not [Blame]." — cold-open diagnosis
- **Why it works:** Three rapid-fire symptoms match the viewer's current problem before any explanation; the "It's not X" turn creates the gap. Pairs naturally with a question title and a fixed counter stamp.
- **Examples for us:** "Full Bars, Slow Pages, Buffering? It's Not Your Wi-Fi." · "Fan Loud, PC Hot, Games Stuttering? It's Not the GPU." · "Phone Charging Slow? It's Not the Battery."
- **Evidence:** Full Wi-Fi bars but slow internet? Here's why (103 views, 19h, **weak**); Why is my WiFi so slow with full bars? It's not the signal (98 views, 1 day, **weak**); Wi-Fi Connected But No Internet? Fix It in 10 Seconds! (384 views, 13h, **weak**). The *frame* is being spammed at tiny volume — unproven as a title, but it is a strong spoken cold-open regardless.
- **Status:** **NEW as an opening structure.** 017 "Your PC Isn't Old - It's Clogged" is the statement version.

### T13. "The Truth About [Thing You Own]" — contrarian verdict
- **Why it works:** Promises the viewer is being misled by marketing; the more ordinary the object, the stronger the pull.
- **Examples for us:** "The Truth About 'Gaming' Keyboards" (068 — already used), "The Truth About 144Hz Monitors", "The Truth About 'Fast' Chargers", "The Truth About Extended Warranties".
- **Evidence:** 068 is ours and unproven; in the snapshot, SSD/Myths content is mostly weak (see §2). The nearest proven neighbours are "Mistakes" and "Don't" titles, not "The truth about".
- **Status:** **USED once (068); weak signal — do not over-rotate.**

### T14. "Free? [Objection]. Can It [Do the Job]?" — staccato test
- **Why it works:** One-word verdict + objection + challenge; reads like a test, not a tip.
- **Examples for us:** "Free. 5 GB. Can It Beat ChatGPT?" (023 already did this) · "Free. No Install. Can It Replace Photoshop?" · "Built In. Free. Does Windows Defender Beat Paid Antivirus?" (for 060).
- **Evidence:** Our 023 itself; no strong fresh comparator in the snapshot.
- **Status:** **USED once (023).** Reusable as a series only if the test is real in the script.

**Title mechanics seen in the snapshot (observations, not causal claims):** put the object noun first ("Windows", "USB-C", "iPhone", "SSD"); use a short payoff clause after a dash, comma or period ("— Fix It", ". Do This Instead.", "Here's Why", "Which Is Actually Worth It?"); numbers work when they are *specific and surprising* ("$129", "$150", "80×", "50GB", "10-second"); emoji and ALL-CAPS hype are common on low-performing spam uploads in the same shelves — we should keep our title-tile look clean and let the words carry it. Our existing titles already do the noun-first and dash-clause parts well.

---

## 4. Visual / format experiments inside the existing theme system (8)

Constraints from the code (checked, no edits needed): `scripts/make_short.py` reads `#title`, `#counter`, `#theme`, `#palette`, `#photos`, `#scene` from the script header and passes `title` and `counter` to `renderer.frame(...)`. `titles` are drawn as a title tile; `counter` is auto-incremented **only** if it matches `PREFIX n/m` (`_COUNTER_RE = ^(.*?)(\d+)\s*/\s*(\d+)\s*$`); any other text is drawn as a fixed stamp. The stickman pose cycles through a fixed 9-pose `CYCLE` on every karaoke cue, so poses are **not** directly assignable per beat without a code change — these experiments deliberately do not rely on that.

| # | Experiment | What changes (script-level only) | Theme fit | Why it should help |
|---|---|---|---|---|
| V1 | **Question on the title tile** | `#title:` is a question ("Why Wi-Fi Dies in the Next Room?"); first spoken sentence repeats the question in 6–9 words; answer lands by sentence 2–3. `#counter:` fixed "WHY?" or the answer keyword ("WALLS"). | blueprint, terminal | Only 4 of 72 titles carry a question mark; the other 68 are statements. A question the viewer has actually asked themselves is the cheapest retention bet, and it mirrors the T3/T12 wave. |
| V2 | **Fixed "→" stamp instead of a numbered counter** | `#counter:` fixed text with an arrow or slash-free verdict: "BEFORE → AFTER", "MYTH → FACT", "60Hz → 144Hz", "80× SLOWER", "$150 → $15". Script is two explicit beats: first sentence = state A, second = state B. | neon, magazine | Every one of 053–072 uses `#counter` as "LABEL 1/N" (PORT 1/3, WIFI 1/4, …), so the stamp slot currently shows the same kind of info in every video. A fixed stamp adds a second piece of on-screen information for free and gives the pivot word a visual anchor. (Anything not ending in `n/m` is drawn as-is.) |
| V3 | **Price / number on the title tile** | Put a concrete number in `#title` ("What's Inside a $129 USB-C Cable?", "Free Up 50GB…", "80× Slower") and repeat it in `#counter` ("$129" / "80×"). Spoken first sentence delivers the number in the first 2 seconds. | magazine (price-tag look), neon | Numbers in titles are doing work in the snapshot ($129, $150, $5, 3.3M-view "$0"/hidden-secrets examples). Our 034/039 already do it — make it systematic. |
| V4 | **Cold-open diagnosis: three symptom cues, then the pivot** | Script opens with three 2–4 word symptom fragments ("Full bars. Slow pages. Buffering."). First karaoke cue fires on "Full bars."; `#counter:` fixed "NOT YOUR WI-FI". `#title:` the question form. | terminal, blueprint | The first caption cue appears immediately and the three fragments look like a diagnosis checklist; matches T12. Test against our usual "statement first" open. |
| V5 | **Wrong-way / right-way beat map** | Sentence 1: name the habit ("Don't vacuum your PC."). Sentence 2: "Do this instead." Sentence 3+: the method. `#counter:` "MISTAKE 1/3" (auto-increments) or fixed "STOP → THIS". | scrapbook, magazine | This is T2 turned into timing: the "Do this instead" pivot lands at ~2–3 seconds, which is exactly when Shorts viewers decide. |
| V6 | **Episodic series stamp** | `#title:` "[Topic] Mistakes #N: [Specific]" and `#counter:` "MISTAKE 1/3" → "2/3" → "3/3". Use the same theme + palette + photo set for the whole sub-series (e.g. all "PC Build Mistakes" in blueprint/teal) so the shelf shows a recognisable family. | blueprint (PC build), neon (phone) | Numbered sequels are being actively copied right now (`a6gnSoJ025I`); visual consistency is what turns a one-off into a series. |
| V7 | **Teardown-by-drawing scene** | `#theme: blueprint` + `#scene:` variant that shows the object large; the script narrates "inside" layers ("Outside: plastic. Inside: four wires. One of them is only for power."). No new art required — the stickman points at the photo panel / title area while captions carry the labels. | blueprint, terminal | Rides the cable/connector wave (`_XyHaasHs7M`, `rBmcemHrqB4`) without needing real teardown footage. Weak point: our art is diagrams, not real internals — keep the claims simple and accurate. |
| V8 | **Loop-back ending** | Final spoken sentence re-uses the title's key phrase as a consequence ("…which is why your Wi-Fi dies in the next room."). No "Follow for more" after it — move the CTA one sentence earlier so the last words match the first frame (the title tile is on screen the whole time). | all | This is the only visual change the loop actually sees: last caption = title tile. Standard Shorts advice; **weak evidence in our snapshot** — test on 3 scripts before making it a rule. Nothing in our 72 scripts currently loops. |

---

## 5. Top 5 recommended experiments for scripts 073–092

Each gets at least 3 scripts so a single topic flop doesn't kill the format. Compare 1-second and 3-second retention (and swipe-away) against the channel's own baseline from videos 001–072 — not against the view counts in §2.

1. **T1 "It's Over For [Incumbent]" — 4 scripts.** This is the single largest unused hook and the strongest verified outlier in the niche. Pick replacements we can demonstrate with our stickman in 2–3 beats and where the incumbent is something the viewer actively dislikes: Windows Search (Everything, callback to 006), paid PDF editors, paid AI subscriptions (callback to 022/023/067), phone bloatware/ad settings (callback to 047/059). Title tile: the verdict. Counter: fixed "IT'S OVER" or "FREE".
2. **T2 + V5 "Don't X. Do This Instead." with wrong-way/right-way beat map — 3 scripts.** Habits people actually have and can verify at home: vacuuming a PC, deleting files to free space (callback to 039), charging to 100% (callback to 051, but a different habit than the myth list), buying storage by "GB" alone (callback to 034). Spoken sentence 1 = the habit; sentence 2 = "Do this instead."
3. **V1 + T3 "Why Does [Everyday Annoyance]…?" with question title tile — 3 scripts.** Take the strongest unexplained symptoms we already touch: Wi-Fi dying in the next room/walls (056 follow-up with a physical explanation), Wi-Fi slowing in the evening / at night, laptop fan screaming only when plugged in, phone slowing down at low battery. Keep the answer to one mechanism per script.
4. **T6 "New [Device]? Change These Settings First" — 3 scripts, timed to the 17 Dec–early Jan gifting window.** Per devicetype: new phone (privacy/ads, notification spam, camera upload — not already covered by 059), new laptop (battery charge limit, fresh-start clutter, power mode), new PC/router (finish 071's idea as "New Router? Do This First"; new-PC first-boot tweaks). Same format each time, different theme (phone = neon, laptop = magazine, router = blueprint). This window closes by mid-January; treat later as evergreen "setup" content.
5. **T7 + V6 "PC Build Mistakes #1/#2/#3" episodic mini-series — 3 scripts.** One series only, one theme/palette for all three (blueprint/teal), titles "PC Build Mistake #1: …" etc., `#counter: MISTAKE 1/3`. Concrete mistakes we have not covered: RAM in the wrong slots / XMP off, monitor cable plugged into the motherboard instead of the GPU, cooler not seated / plastic sticker not removed, PSU cable re-use from an old build. Cross-link the three scripts in the "Follow for more" line.

**Remaining 4 slots (073–092) as controls:** 2 scripts in our proven "Your X is lying / Fix It" style (no experiment) so the baseline keeps moving, plus 2 in T4 "What's Inside…" (one USB-C cable with the $129 contrast, one "fake 2TB USB drive" tie-in to 034) as a sixth bet. That is 16 experiment scripts + 4 baseline scripts.

**What not to bother with right now:** generic "5 Tech Myths" lists (dozens of tiny copies in the last 4 days), "POV:" openings, "AI tools 2027" listicles, and plain "GTA 6 / iPhone 18 settings" trend-jacks without our own topic underneath. Also do not chase the "Wi-Fi dies in the next room" title verbatim — several channels just posted it; use the question format on our own mechanism instead.

---

## 6. Weak signals — flagged, do not treat as proof

- **"Why Wi-Fi dies in the next room" / "full bars but slow"**: 4+ uploads in the last 24h, all 34–1.1K views. It's a circulating hook, not a winner. (Verified views.)
- **"Why Your USB-C Cable Is 80× Slower (Inside the Plug)"**: 1.2K views, 3 hours old. Title pattern is unproven; the *parent* topic (USB-C cables) is proven by `_XyHaasHs7M` and `rBmcemHrqB4`.
- **"Tech myths" as a keyword**: 10 uploads in 4 days, max 1.6K views.
- **"Settings you should change" phone spam**: many sub-1.5K uploads in the last 24h; the winners in that lane are the iPhone 18 / PS5 / GTA 6 named-device ones (770K–1M), which suggests the device name and timing matter more than the generic phrase.
- **Paid-vs-free AI** framing: mixed (24K/17K/152K vs 2.6K and a 3-view upload).
- **POV / meme-tech**: occasional 300K (Charging Old Smartphones Be Like…) but not the winners in our niche's shelves.
- **AI-slop policy headlines**: context only; we have not read the actual policy text and have no evidence it affects our channel. The actionable part is simply "keep scripts original and specific".

---

## 7. Sources checked

**YouTube Shorts search shelf, en-US, retrieved 17 Dec 2026** (query → Shorts filter). Queries run (33): windows 11 tips; pc tips; hidden windows settings; free pc tools; windows tricks; computer tips; windows 11; pc mistakes; wifi tips; phone tips; android tips; free ai tools; tech myths; settings you should change; turn off this setting; laptop tips; free websites; chatgpt tricks; how it works tech; old phone; usb; ssd; router; phone scam (0 Shorts returned); battery; never do this pc; stop doing this tech; why your wifi; hidden features; ai tools; tech facts; plus fresh pulls of pc tips and windows 11 late in the session to re-check a row. View counts, ages and titles were read from each Short's search-result accessibility text; IDs are listed in §2 so any row can be re-checked at `https://youtube.com/shorts/<id>`.

Key Shorts cited (id, as displayed):
`mYyt-XsXENU` It's Actually Over For File Explorer!! · `ht1QICwijw0` PC Building Mistakes · `a6gnSoJ025I` Your RAM might be in the wrong slots | PC Build Mistakes #2 · `LhOh6Jp1B7k` Don't vacuum your PC. Do this instead · `73TyaCoCJVY` Don't Buy USB Drive · `lk0Sf3FICDE` Never Clean Your PC Like This · `SDFaaaRGb9A` Your Windows Key Has Hidden Secrets! · `bPqaUfIijRA` Your TV Has Hidden Features You Never Knew About! · `w6IdDK6UEnQ` Your Phone's Hidden Spy! Turn Off! · `25of2ZJ56KE` Every SSD Has Storage You Can't Use · `idRhSefRjCg` Why Do USB Plugs Only Fit One Way? · `_XyHaasHs7M` What's Inside Apple's $129 Usb-C Cable? · `rBmcemHrqB4` USB Colors Actually Matter! · `-PEiDV9cCU0` USB A to C is Better??? · `M9jE3WEnME0` Change These Settings on Your iPhone 18 Pro · `ixDTGft0xi4` iPhone 18 Settings You NEED To Change! · `NDUS83cvBCg` 5 iPhone settings you MUST change! · `xOdrDXkhYd8` Annoying Windows Settings to Disable · `ycCJ6856zgU` Change These 5 GTA 6 Settings FIRST · `CHSa-XFShHw` You Need To Change These PS5 Settings Right Now! · `UJBtWEfHlro` How to Speed up Your Laptop · `6RvbxAUVmIE` Laptop Tricks 99% People Don't Know · `TD4q6_YxVUw` Turn your old laptop into a router · `cJ_PUvVJi4I` SIM Router vs AirFiber – Which Is Actually Worth Buying? · `2upEPSSCmSo` HDD vs SSD vs NVMe · `vorUcT6KQyo` How One Tiny Chip Becomes a $3,000 Gaming PC · `elFhyz9cuyQ` 📱 PHONE ADS PROBLEM SOLVE! · `QiZNqIm5Vjw` How to Turn Off Google Ads on Android · `_rorfzKZInY` Top 5 AI Tools 2026! · `x_dgVb9g-xg` Biggest AI Tools You NEED to Know! · `KLoJbMwcv0s` Stop Using the Wrong AI Tool! · `0uc3_k-j_aU` This is How Wi-Fi Signal Works · `4R6Em3yAhR0` ChatGPT tricks · `pgIsCyTvLec` Tips I wish I knew for my First PC · `p4T37zcBty0` Windows 11 vs XP (two guys arguing) · `LhOh6Jp1B7k` (as above) · weak-signal rows: `v1Ei-Us8ovc`, `on1GfCFGDC4`, `CdUtpEfKrdM`, `Fh62fdFt5Do`, `1-MVvcms3wU`, `5kkGpFUr0bc`.

**Google News RSS, retrieved 17 Dec 2026:**
- "faceless youtube shorts 2026" → Mashable (21 Jul 2026), Tech Times (15 Jul 2026), Yahoo Tech (18 Jun 2026), Forbes (25 Sep 2026), ContentGrip (4 Nov 2026), Backstage (4 Dec 2026), Shopify (30 Nov 2026 / 2 Dec 2026), Influencer Marketing Hub (3 Dec 2026), AWISEE (10 Nov 2025), Search Engine Journal (2 Mar 2026).
- YouTube inauthentic-content / AI-slop policy (last 120 days) → HackerNoon (13 Sep 2026), The Tribune (12 Sep 2026), Knup.com (29 Nov 2026).
- "YouTube Shorts hooks retention creators" (last 60 days) → Metricool "21 Short Video Ideas That Actually Get Views (2026)" (10 Dec 2026), Backstage (4 Dec 2026), Net Influencer (24 Nov 2026), Fello AI (18 Nov 2026). Headlines only; the Metricool article itself did not render through the fetcher.

**Repo files read:** `scripts-text/001–072` (all titles; several full scripts incl. 038, 052), `ideas/validated-ideas.md`, `ideas/idea-bank.md`, `CHECKPOINT.md`, and the read-only interface parts of `scripts/make_short.py` (`read_script`, `compose_frames`) and `scripts/themes/` (`progress_counter`, `_COUNTER_RE`, `CYCLE`, neon renderer's `frame`/title tile) to confirm which experiments need no code change.

**Tools that failed / were unavailable (so the method is reproducible):**
- `websearch` → HTTP 402 (search quota/payment error).
- Bing HTML and `format=rss` → returned generic YouTube homepage/definition results for every query, not usable.
- DuckDuckGo HTML → bot challenge; Mojeek and Marginalia → JS/bot challenge.
- `scripts/research.py quota` → "No API key found" (no `YOUTUBE_API_KEY` in the environment/`.env`); `data/` findings from 16 Dec were used only as background, not re-queried.
- The Metricool article and Google News redirect links did not return article text through the fetcher, so only their headlines/dates are cited.

**Method note for the next agent:** the working YouTube path was plain HTTP GET of `https://www.youtube.com/results?search_query=<q>&sp=EgIYAQ%253D%253D&gl=US&hl=en` and parsing `ytInitialData` → `shortsLockupViewModel` → `accessibilityText` ("<title>, <views>, <age> - play Short"). The throwaway scripts used live at `%TEMP%\opencode\yt_shorts.py` and `%TEMP%\opencode\yt_probe.py`, outside the repo. Re-running on another date gives a fresh, free snapshot of the Shorts shelf without the Data API.
