# Research R2 — Reddit pain points, 17 Dec 2026

**Agent:** R2 (Dork Solutions swarm) · **Window covered:** 17 Nov – 17 Dec 2026 (mostly 10–17 Dec)
**Deliverable owner:** `ideas/research-reddit-dec17.md` only. No scripts, no renders, no commits.

## How the evidence was gathered

- Direct Reddit (`reddit.com`, `old.reddit.com`, `api.reddit.com`), DuckDuckGo, Mojeek and Bing were blocked or returned garbage from this environment; the `websearch` tool was rate-limited (429/402).
- Reddit posts were pulled from the **Arctic Shift public Reddit archive API** (`arctic-shift.photon-reddit.com/api/posts/search` and `/api/posts/ids`). Titles, scores, comment counts, dates and links below are real archive records fetched 17 Dec 2026. Selftext quotes are from the archive's `selftext` field.
- Score caveat: the archive only refreshes scores after ~36 h, and rate-limits bursts (HTTP 422). Fresh posts (<36 h) may show lower scores than they have on Reddit right now. Treat low-score items as "recurring topic" evidence, not viral evidence.
- News/trend context came from **Google News RSS** searches (Dec 2026 headlines, sources and dates noted) and a direct fetch of `windowslatest.com` on 17 Dec 2026.
- Existing titles in `scripts-text/` (001–072) were checked for each item; the closest script is noted so we don't repeat ourselves.

**Legend:** STRONG = high score/comments or confirmed by multiple outlets · MEDIUM = one solid thread or repeated low-score threads · WEAK = single low-engagement post / self-promo · **Verify** = fact is news-reported, a leak, or a user anecdote and must be checked on-device before scripting.

---

## Top 5 most clickable (publish these first)

| Rank | Item | Why it should be clicked |
|---|---|---|
| 1 | **R2-17** ChatGPT Chat+Work merge drained limits | Hundreds of comments across r/ChatGPT on 17 Dec alone; affects ordinary $20 users, not just coders. Massive "is it just me?" search intent. Time-sensitive — publish within days. |
| 2 | **R2-15** iPhone alarm can ring silently | Universal fear (missing a flight, shift, exam), evergreen, and freshly fuelled by iOS 27.3 reports. Perfect "test it tonight" loop. |
| 3 | **R2-01** Task Manager CPU speed bug | Microsoft-confirmed bug + PCWorld/Tom's Hardware/XDA coverage this week. "Is my PC throttled?" panic is a huge search. Sequel to our 041. |
| 4 | **R2-11** RAM prices: buy now or wait? | r/pcmasterrace's biggest active topic: 4,661-pt joke post, 2,221-pt price-drop post, 464-pt Samsung price-hike post. Decision content, not news. |
| 5 | **R2-04** Windows Mail now shows ads ($1.99/mo) | Outrage + a concrete price + "free thing got worse". 350-pt post on r/Windows11 and Windows Latest's story this week. |

Runners-up: R2-03 (Secure Boot boot loops), R2-05 ("Where are the ads?", 723 comments), R2-06 (legacy BIOS / next Windows), R2-18 (2016 GPU runs a 35B AI model).

---

## Pain points

### R2-01 · Task Manager reports CPU speed far too low after recent updates
- **Pain point:** "Is my CPU throttled?" — Task Manager shows a much lower clock than the real speed since the November/December 2026 updates.
- **Evidence:**
  - r/Windows11 — "Windows 11 KB5143899 is the third forced update in four days, after December's Patch Tuesday broke Bluetooth calls and Task Manager…" (12 Dec, 343 pts, 78 comments) https://reddit.com/r/Windows11/comments/1yj0aul
  - Windows Latest, 11 Dec: "It's not just you if your Windows 11 PC looks underclocked after the December 2026 update…"; 14 Dec: "Microsoft confirms recent Windows 11 updates can make your CPU look slower than it really is, and there's no fix yet"
  - XDA 12 Dec "Microsoft confirms a Windows 11 bug where Task Manager lies about your CPU speed"; Tom's Hardware 12 Dec "Microsoft admits Task Manager might misreport CPU clocks after the November Windows update"; PCWorld 15 Dec "Your Windows 11 CPU isn't throttled. Task Manager is just wrong"
- **Why common:** Microsoft-confirmed regression hitting every patched Win11 PC; people check Task Manager after every slowdown.
- **Signal:** STRONG
- **Title (46):** `Task Manager Says Your CPU Is Slow. It's Lying`
- **3-beat:**
  - Hook (8): "Is your CPU suddenly running at half speed?"
  - Payoff (≈56): "Don't panic yet. After the November and December 2026 updates, Task Manager can show the wrong CPU clock, sometimes far below the real speed. Microsoft confirmed it's a display bug, not real throttling. To see your true clock, check your BIOS or a tool like HWiNFO64. Until a fix ships, ignore that number."
  - Loop (9): "Follow for more Windows bugs that are worth ignoring."
- **Theme / palette:** `blueprint` / `amber` — technical explainer with a "spec sheet" feel.
- **Closest existing script:** 041 "Task Manager Lies: Check These 3 Numbers Instead" — same app, different bug; can cross-reference in pinned comment.
- **Verify:** Microsoft's exact wording and whether a fix shipped after 15 Dec; HWiNFO64/BIOS as reliable true-clock check.

### R2-02 · December updates broke Bluetooth calling; three forced updates in four days
- **Pain point:** Bluetooth headset/calling stopped working mid-December and users don't know if it's their headset or Windows.
- **Evidence:**
  - r/Windows11 — KB5143899 thread (12 Dec, 343 pts, 78 comments) https://reddit.com/r/Windows11/comments/1yj0aul
  - Notebookcheck, 10 Dec: "Microsoft confirms Windows 11 KB5135566 breaks Bluetooth calling"
  - gHacks, 13 Dec: "Windows 11 KB5143899 Fixes Bluetooth Calling, but Task Manager Still Shows the Wrong CPU Speed"
  - Windows Latest, 12 Dec: "Windows 11 KB5143899 is the third forced update in four days…"; The Register 14 Dec "Users report December Windows 11 update falling at the final hurdle"; MakeUseOf 11 Dec "Windows 11's December update has a second bug, and this one breaks Windows Hello"
- **Why common:** Patch Tuesday fallout every month; people blame their hardware first.
- **Signal:** STRONG
- **Title (44):** `Windows Update Broke Bluetooth Calls. Again.`
- **3-beat:**
  - Hook (8): "Did your Bluetooth headset stop working this week?"
  - Payoff (≈57): "It might not be your headset. The December 2026 Patch Tuesday update broke Bluetooth calling on some Windows 11 PCs, and Microsoft has confirmed it. It then pushed a third forced update in four days, KB5143899, to fix Bluetooth calls. So check Windows Update first, install everything pending, and only then start troubleshooting your headset or drivers."
  - Loop (8): "Follow for quick fixes when updates break things."
- **Theme / palette:** `magazine` / `coral` — news-cover look, urgent.
- **Closest existing script:** none (028 Ethernet, 027 CPU fan are hardware faults, not update regressions).
- **Verify:** Whether KB5143899 fully resolves Bluetooth calling on all affected builds; KB numbers/dates before naming them on screen.

### R2-03 · Expired Secure Boot certificates trapping older PCs in boot loops
- **Pain point:** PC won't boot / restarts repeatedly / update fails on older Asus, MSI, Gigabyte and ASRock boards — suspected Secure Boot certificate expiry.
- **Evidence:**
  - r/pcmasterrace — "Expired Secure Boot Certificates Trap PC Gamers in Windows 11 Boot Loops on Older Asus, MSI, Gigabyte, and ASROCK Motherboards" (16 Dec, 236 pts, 25 comments) https://reddit.com/r/pcmasterrace/comments/1ymji6w
  - Google News headlines: TechRadar 4 Dec "'Affected devices might restart repeatedly' or may not boot at all: Microsoft admits Windows 11's latest update has a nasty bug"; Windows Latest 17 Oct "Windows 11's last Secure Boot deadline hits Monday…"; TweakTown 31 Oct "My PC missed Microsoft's new Secure Boot certificates, and Windows Update wasn't the problem"; Windows Latest "Microsoft: Don't panic if you missed the Windows 11 Secure Boot update"
- **Why common:** 2026 is the Secure Boot certificate transition year; older boards and dual-boot/Linux setups are most exposed.
- **Signal:** STRONG (topic), MEDIUM (specific fix path)
- **Title (42):** `A Windows Update Can Boot-Loop Your Old PC`
- **3-beat:**
  - Hook (9): "Did your PC suddenly stop booting after an update?"
  - Payoff (≈62): "Look at Secure Boot. Older Secure Boot certificates are expiring, and when yours has, some older motherboards get stuck in a boot loop or fail updates. Check Windows Update for Secure Boot certificate updates, and check your motherboard maker's support page for a firmware update. And if your PC still boots fine, back it up before your next restart."
  - Loop (8): "Follow for more fixes before your next reboot."
- **Theme / palette:** `blueprint` / `cyan` — firmware/diagram explainer.
- **Closest existing script:** 070 "Windows Backup Is Not What You Think" (backup angle only).
- **Verify:** Exact check method (Windows Security > Device security, or `msinfo32`/PowerShell), which boards are affected, and Microsoft's official recovery steps. Don't show a fix we haven't tested. Could also be a pure "how to check you're safe" Short if the fix is too firmware-specific.

### R2-04 · Free Windows Mail replaced by an Outlook with ads; $1.99/mo to remove them
- **Pain point:** Ads between emails in the new Outlook for Windows; removing them costs money; users miss the old Mail app.
- **Evidence:**
  - r/Windows11 — "Windows 11 Mail app was free, but the new Outlook that replaced it puts ads between your emails, and removing them costs $1.99 a month" (15 Dec, 350 pts, 85 comments) https://reddit.com/r/Windows11/comments/1ylhs2f
  - r/Windows11 — "Classic Outlook just won: Microsoft adds six more years of support, to at least 2035…" (16 Dec, 272 pts, 41 comments) https://reddit.com/r/Windows11/comments/1ymguk0
  - Windows Latest, 15 Dec: "Windows 11 Mail app was free, but the new Outlook that replaced it puts ads between your emails, and removing them costs $1.99 a month" (author saw a Norton VPN ad in a small inbox)
- **Why common:** Every Windows 11 user who opens Mail hits this; recurring "ads in Windows" sore spot.
- **Signal:** STRONG
- **Title (35):** `Your Windows Mail App Now Shows Ads`
- **3-beat:**
  - Hook (7): "Your Windows Mail app now shows ads."
  - Payoff (≈57): "Microsoft replaced the free Mail app with the new Outlook, and it puts ads between your emails. Removing them costs about $1.99 a month, nearly twenty dollars a year. Use your email in a browser, switch to a free client like Thunderbird, or stay on Classic Outlook, which Microsoft now supports to at least 2035."
  - Loop (9): "Follow so you don't pay for what was free."
- **Theme / palette:** `magazine` / `rose` — editorial "cover story".
- **Closest existing script:** 011 "Turn Off Windows Ads Right Now" (settings toggles; this is an app-replacement angle, not duplicate).
- **Verify:** $1.99/mo tier details and region availability; Classic Outlook 2035 support (Windows Latest, 16 Dec).

### R2-05 · "Where are the ads?" — users genuinely don't see them (723-comment thread)
- **Pain point:** Half of Windows 11 users swear there are no ads; the other half see them everywhere. Both sides argue; nobody shows where they actually hide.
- **Evidence:**
  - r/Windows11 — "I'm no liar! Where are the ads??" (15 Dec, 325 pts, 723 comments) https://reddit.com/r/Windows11/comments/1yl50km — selftext: user has never seen an ad and was called a liar; asks where people see them.
  - Windows Latest, 14 Dec: "Windows 7's weather gadget only showed the weather, but Windows 11's Weather app shows ads that stay on screen as you scroll" (Booking.com ads seen while scrolling); 15 Dec Outlook ads story.
- **Why common:** Rollout, region and existing toggles change what people see; it's a perennial argument on r/Windows11.
- **Signal:** STRONG (engagement), MEDIUM (topic is soft)
- **Title (38):** `You Say Windows Has No Ads. Look Here.`
- **3-beat:**
  - Hook (8): "You've never seen an ad on Windows? Look."
  - Payoff (≈64): "They hide where you don't call them ads. Start menu recommendations. Lock screen tips. Settings suggestions. The new Outlook between emails. The Weather app as you scroll. Edge's shopping and news feeds. A Windows 11 thread asking where the ads are got over seven hundred comments. To cut them, open Settings, Privacy and security, General, and turn off the advertising options, then kill suggestions in Start and Notifications."
  - Loop (8): "Follow for the settings Microsoft won't point out."
  - **Note:** hook + payoff = 72 words, top of our 55–80 range; drop one list item if the read feels rushed.
- **Theme / palette:** `magazine` / `violet` — bold editorial "myth-busting" cover.
- **Closest existing script:** 011 "Turn Off Windows Ads Right Now" — this is the rebuttal/sequel; could be framed as "Part 2" or merged into a pinned comment on 011.
- **Verify:** Exact toggle names/paths on current Win11 (Advertising ID under Privacy & security > General; Start recommendations under Personalization > Start; notification suggestions under System > Notifications).

### R2-06 · Next Windows version drops legacy BIOS and removes bypass code
- **Pain point:** "Will my old PC run the next Windows?" — Microsoft says UEFI becomes mandatory from 2027 and the code that let unsupported PCs boot is being removed.
- **Evidence:**
  - r/Windows11 — "Microsoft warns that the next version of Windows will no longer boot on PCs with a legacy BIOS - UEFI firmware now a hard requirement from 2027" (14 Dec, 875 pts, 214 comments) https://reddit.com/r/Windows11/comments/1yl0k88
  - r/Windows11 — "I've run Windows 11 on an unsupported PC since 2021, but Microsoft is removing the code that lets it boot the next version" (17 Dec, 31 pts, 24 comments) https://reddit.com/r/Windows11/comments/1ympdfq
  - Windows Latest, 16 Dec: "…Microsoft has admitted that the next version of Windows 11, expected to be called 27H2, will mandate UEFI and block bypasses."
- **Why common:** Huge installed base of old PCs and bypassed installs; 875 pts is the top post in our r/Windows11 month sample.
- **Signal:** STRONG
- **Title (41):** `Your PC Won't Boot the Next Windows. Why?`
- **3-beat:**
  - Hook (8): "Your old PC won't run the next Windows."
  - Payoff (≈63): "Microsoft says the next Windows version will require UEFI firmware and drop legacy BIOS boot. It's also removing the code that let unsupported PCs bypass hardware checks. So are you affected? Restart your PC, open System Information, and find BIOS Mode. If it says UEFI, you're on the newer firmware. If it says Legacy, check your motherboard's boot settings before the upgrade arrives."
  - Loop (9): "Follow so you're ready before your next Windows upgrade."
- **Theme / palette:** `blueprint` / `sky` — spec/requirements explainer.
- **Closest existing script:** 031 "Windows 11 vs XP" (nostalgia only); 049 "8GB RAM Is Dead in 2026" (hardware requirements but different).
- **Verify:** Official Microsoft wording (UEFI + Secure Boot/TPM status), timeline ("from 2027", expected 27H2), `msinfo32` BIOS Mode path. Don't imply every Windows 11 PC is affected.

### R2-07 · Rebuilt Windows 11 taskbar Search (WinUI, ~26 MB RAM, quick toggles)
- **Pain point:** Users see a new search box rolling out (or don't have it yet) and ask why Search needs WebView2 / how to get it.
- **Evidence:**
  - r/Windows11 — "Windows 11's modern taskbar Search released with December Patch Tuesday, how to enable it right now if you don't see it due to gradual rollout" (14 Dec, 134 pts, 26 comments) https://reddit.com/r/Windows11/comments/1ykef92
  - r/Windows11 — "Why do we need WebView 2 in search?" (13 Dec, 73 pts, 36 comments) https://reddit.com/r/Windows11/comments/1yjtqag
  - Windows Latest, 14 Dec: rebuilt Search drops WebView2, uses ~26 MB RAM in their testing, toggles brightness/Bluetooth/dark mode from results; still opens at the bottom if the taskbar is on the side or top. (Headlines also: Wccftech 9 Dec "…Faster Search, A Modernized Run Dialog…")
- **Why common:** Gradual rollout means half the userbase has it, half doesn't; WebView2 memory use is a long-running complaint.
- **Signal:** MEDIUM-STRONG
- **Title (40):** `Your Windows Search Bar Just Got Rebuilt`
- **3-beat:**
  - Hook (8): "Windows Search just got a rebuild. Here's how."
  - Payoff (≈60): "December's update started rolling out a new Windows 11 taskbar Search built with WinUI instead of WebView2. Microsoft's tests show about 26 megabytes of RAM, and you can toggle brightness, Bluetooth or dark mode straight from the results. It's a gradual rollout, so you may not have it yet. Install the latest Windows Update and try clicking the search box."
  - Loop (8): "Follow for Windows features before they reach you."
- **Theme / palette:** `neon` / `cyan` — "new feature reveal" energy.
- **Closest existing script:** 006 "Windows Search Is Broken - Fix It Free" (third-party search tool; this is the first-party rebuild).
- **Verify:** How to trigger the rollout (Windows Latest article gives steps; likely ViVeTool — if so, pair with R2-08's warning).

### R2-08 · ViVeTool "Disable" removed features that had already officially rolled out
- **Pain point:** Enthusiasts use ViVeTool to force hidden features, then can't cleanly revert; fear of "messing up" Windows is widespread.
- **Evidence:**
  - r/Windows11 — "Warning about vivetool!!! I hope this is allowed! But it may save someone" (15 Dec, 42 pts, 54 comments) https://reddit.com/r/Windows11/comments/1yl9zfk — selftext: forced the new Search and Run dialog on; later ran "Disable" to revert and it removed features that had already officially rolled out to them.
  - r/Windows11 — "How do I use windows without messing things up ?" (16 Dec, 7 pts, 24 comments) https://reddit.com/r/Windows11/comments/1ymc4ao — selftext: "If I don't update I'm vulnerable, if I do I might get bugs… I'm just scared to use it."
- **Why common:** Every new feature rollout (Search, taskbar, Start) spawns ViVeTool tutorials; most never mention the revert risk.
- **Signal:** MEDIUM
- **Title (39):** `Don't Touch ViVeTool Until You See This`
- **3-beat:**
  - Hook (7): "Stop using ViVeTool to force Windows features."
  - Payoff (≈58): "One Windows 11 user turned on the new Search and Run dialogs with ViVeTool, then ran the Disable command to go back. Instead, it stripped features that had already officially rolled out to them. ViVeTool flips hidden feature flags, and rollouts can share them. So only use it if you're fine waiting for a clean reinstall, and don't treat Disable as an undo button."
  - Loop (8): "Follow for the Windows tweaks that are safe."
- **Theme / palette:** `terminal` / `red` — command-line caution story.
- **Closest existing script:** 037 "5 Hidden Windows 11 Powers You Already Own" (opposite stance: safe built-ins, no ViVeTool).
- **Verify:** The post's exact features (archive selftext was truncated after "such as the resizab…"). Read full post before naming them.

### R2-09 · OneDrive hijacked the Pictures folder; uninstalling didn't fix it
- **Pain point:** Moving Pictures to a new drive fails; OneDrive folder backup keeps redirecting files; uninstalling OneDrive leaves the mess behind.
- **Evidence:**
  - r/Windows11 — "Dealing with onedrive is torture" (12 Dec, 47 pts, 14 comments) https://reddit.com/r/Windows11/comments/1yjd34y — selftext: new hard drive, videos/music moved fine, pictures went horrible; had to disable backup and dig out OneDrive-logo folders, then uninstalled OneDrive again.
- **Why common:** OneDrive backup of known folders is offered during Windows setup; every new-PC buyer who accepts it hits this when they later add or move a drive. Signal is one solid thread this month, not a viral spike.
- **Signal:** MEDIUM-STRONG (evergreen, classic)
- **Title (39):** `OneDrive Took Over Your Pictures Folder`
- **3-beat:**
  - Hook (9): "OneDrive took over your Pictures folder. Get it back."
  - Payoff (≈64): "When OneDrive backs up Pictures, it moves the folder inside OneDrive. Uninstalling the app often doesn't undo that. So first open OneDrive settings, then Sync and backup, Manage backup, and stop backing up Documents, Pictures and Desktop. Then right-click your Pictures folder in File Explorer, open Properties, the Location tab, and move it to where you want it. Reboot and check."
  - Loop (8): "Follow for the Windows fixes that Microsoft buries."
- **Theme / palette:** `scrapbook` / `amber` — warm "your photos" feel, polaroid-friendly.
- **Closest existing script:** 030 "Move iPhone Photos to Your PC Without Paying" (photos, different problem); 070 backup.
- **Verify:** Exact Win11 OneDrive Settings labels and the Properties > Location move flow on the current build.

### R2-10 · Win+Shift+S color picker grabs any hex code
- **Pain point:** "I need the hex code of this color" — designers/coders usually screenshot and use a website; the Snipping Tool already does it.
- **Evidence:**
  - r/Windows11 — "Tip of the Week: If you want to quickly grab the hex code for a colour, just press WIN + Shift + S and then switch to the colour picker" (13 Dec, 170 pts, 24 comments) https://reddit.com/r/Windows11/comments/1yk40qg
- **Why common:** Hidden-in-plain-sight tooltip; the Snipping Tool color picker is rarely mentioned in "Windows tips" lists.
- **Signal:** MEDIUM
- **Title (42):** `Copy Any Color's Hex Code With Win+Shift+S`
- **3-beat:**
  - Hook (9): "Here's a way to grab any color's hex code."
  - Payoff (≈57): "Press Windows plus Shift plus S, then switch to the colour picker icon in the toolbar. Click anything on screen, a logo, a website, a photo, and it gives you the hex code, ready to copy. It works in any app and takes one second. Really handy for design, coding, or matching a color."
  - Loop (9): "Follow for a shortcut that saves you every week."
- **Theme / palette:** `scrapbook` / `teal` — light "sticky-note tip" look.
- **Closest existing script:** 008 "Screenshots Keep Disappearing" and 046 "3 Keyboard Shortcuts…" — tip format overlap, different feature.
- **Verify:** Current Snipping Tool toolbar icon order/label ("Colour picker" / "Color picker") on Win11.

### R2-11 · RAM prices are wild: buy now or wait?
- **Pain point:** Memory prices exploded in 2026; builders don't know whether to buy now, wait, or buy used.
- **Evidence:**
  - r/pcmasterrace — "Bought 32GB of RAM today. Who tf is this guy outside my window?" (15 Dec, 4,661 pts, 118 comments) https://reddit.com/r/pcmasterrace/comments/1ylcuzj
  - r/pcmasterrace — "DDR5 Spot Prices Fall Over 7% in 30 Days and DDR4 Drops 11%, Cracks in the AI Data Center Boom Could Finally Lower RAM Prices" (10 Dec, 2,221 pts, 178 comments) https://reddit.com/r/pcmasterrace/comments/1yhrvrx
  - r/pcmasterrace — "Samsung's 4th Price hike on RAM" (11 Dec, 464 pts, 140 comments) https://reddit.com/r/pcmasterrace/comments/1yi8h9c
  - r/Windows10 — "Just buy a Copilot+ PC, Microsoft tells Windows 10 users who decline Windows 11, even as RAM prices soar and it pitches cheap 8GB laptops to everyone else" (6 Dec, 69 pts, 22 comments) https://reddit.com/r/Windows10/comments/1ye8yt2
  - r/android — "Snapdragon 8 Elite Gen 6 prices leak, suggests it could cost up to $350" (15 Dec, 403 pts, 151 comments) https://reddit.com/r/android/comments/1yltmmk ; "Refurbished Memory to Power Over 50 Million Smartphones in 2027 as the Memory Crunch Pushes OEMs to Cut Costs" (15 Dec, 109 pts, 13 comments) https://reddit.com/r/android/comments/1yljcjt
- **Why common:** RAM is the #1 build-cost story of late 2026; spills into phones and prebuilts.
- **Signal:** STRONG
- **Title (37):** `RAM Prices Are Wild. Buy Now or Wait?`
- **3-beat:**
  - Hook (8): "Should you buy RAM right now? Probably not."
  - Payoff (≈55): "RAM prices exploded this year. Reddit is joking that 32 gigabytes now costs a fortune, and reports say Samsung raised prices again. But one report says DDR5 spot prices fell seven percent in thirty days, so the market may be cooling. Check the price per gigabyte, avoid panic buying, and wait if you can."
  - Loop (8): "Follow before you order your next PC part."
- **Theme / palette:** `magazine` / `magenta` — big bold money-story cover.
- **Closest existing script:** 049 "8GB RAM Is Dead in 2026" (capacity advice, not pricing); 025/065 builds.
- **Verify:** "7% in 30 days" and "Samsung 4th hike" are from linked news headlines shared on Reddit — cite as "reported", and check current prices before publishing. Don't give financial advice; frame as "check price per GB".

### R2-12 · SSD "45% off" that is really a price increase
- **Pain point:** Fake list-price discounts on SSDs; buyers can't tell if a deal is real.
- **Evidence:**
  - r/pcmasterrace — "2TB Samsung Pro SSD — Can someone explain this to me like I'm stupid: How is this 45% discount on a list price that never existed rather than a 100% increase based on the price last year?" (16 Dec, 35 pts, 40 comments) https://reddit.com/r/pcmasterrace/comments/1ymo97q
- **Why common:** Holiday sales + memory crunch = inflated "was" prices everywhere; 40 comments on a 35-pt post means high debate.
- **Signal:** MEDIUM
- **Title (40):** `That SSD 'Discount' Is Probably Not Real`
- **3-beat:**
  - Hook (9): "That 45 percent off SSD is not a discount."
  - Payoff (≈62): "A Reddit post called out a 2TB Samsung SSD advertised at 45 percent off, when it cost far less last year. So ignore the discount percentage. Divide the price by the capacity to get cost per terabyte. Compare a few retailers, check price history with a browser extension, and only buy when the per-terabyte price actually drops."
  - Loop (8): "Follow so you never fall for fake discounts."
- **Theme / palette:** `magazine` / `gold` — consumer-money exposé.
- **Closest existing script:** 034 "Why a $15 USB Stick Isn't the Same as a $150 One" (storage pricing, different lesson); 043 SSD vs HDD.
- **Verify:** Pricing claims are time-sensitive and anecdotal; keep to method ("cost per TB") and avoid naming a specific drive price. Check holiday-sale data before publishing.

### R2-13 · Weather app eating 1.2 GB of RAM (web apps dressed as native)
- **Pain point:** PC feels short on RAM; built-in apps are secretly huge web wrappers.
- **Evidence:**
  - r/Windows11 — "Microsoft says 'Windows runs on WinUI' and shows off Apple's native apps, but its own Outlook, Teams and Weather apps are still web-based" (14 Dec, 700 pts, 140 comments) https://reddit.com/r/Windows11/comments/1ykoa9s
  - Windows Latest, 14 Dec (article text): "the new Outlook idled at up to 636MB of RAM, Teams at close to 1GB and Weather at over 1.2GB"; 14 Dec Weather-ads story.
- **Why common:** Low-RAM laptops (8 GB) are still sold (R2-11); closing built-ins is a free speed win.
- **Signal:** MEDIUM
- **Title (39):** `Your Weather App Is Eating 1.2GB of RAM`
- **3-beat:**
  - Hook (8): "Your Weather app is eating 1.2GB of RAM."
  - Payoff (≈61): "Windows Latest measured Windows 11's built-in apps and found the Weather app idling at over 1.2 gigabytes of RAM, Outlook at up to 636 megabytes, and Teams close to a gigabyte. Why? They're mostly web apps wrapped to look native. So if your PC feels short on memory, close Weather, Outlook and Teams when you don't need them, and use the taskbar widget for a quick forecast instead."
  - Loop (8): "Follow so you know what's eating your RAM."
- **Theme / palette:** `neon` / `red` — shock-stat reveal.
- **Closest existing script:** 057 "Free Up RAM Without Restarting" (fix; this is the "why" + which apps).
- **Verify:** These are Windows Latest's measurements, not ours — say "measured by Windows Latest", don't present as universal. Taskbar widget recommendation is safe.

### R2-14 · Clipchamp won't export 4K video without Microsoft 365
- **Pain point:** Free built-in editor caps exports at 1080p; 4K export button disappears after trimming a 4K clip.
- **Evidence:**
  - Windows Latest, 16 Dec: "Microsoft used to make great free apps like Windows Movie Maker, but now Windows 11's Clipchamp won't export my own 4K iPhone video unless I pay for Microsoft 365" (free version caps exports at 1080p)
  - Supporting Reddit signal (not about Clipchamp specifically): r/Windows11 WinUI/web-apps thread (14 Dec, 700 pts, 140 comments) https://reddit.com/r/Windows11/comments/1ykoa9s
- **Why common:** Everyone editing phone footage on a new PC opens the preinstalled editor first.
- **Signal:** MEDIUM (news-reported; no dedicated Reddit thread found)
- **Title (42):** `Windows' Free Video Editor Won't Export 4K`
- **3-beat:**
  - Hook (8): "Windows' free video editor won't export your 4K."
  - Payoff (≈59): "If you trim a 4K clip in Clipchamp and the export button disappears, that's not a bug. The free version caps exports at 1080p, and 4K needs Microsoft 365. The old Windows Movie Maker saved whatever you threw at it. So for free 4K, use a free desktop editor like DaVinci Resolve, CapCut, or Shotcut. Or export at 1080p if that's enough."
  - Loop (8): "Follow for free tools that actually stay free."
- **Theme / palette:** `magazine` / `orange` — editorial "they changed it" story.
- **Closest existing script:** 048 "Free Video Editors That Don't Suck" — strong overlap; this could be a sequel ("Why I stopped using Windows' built-in editor") or folded into a pinned comment on 048.
- **Verify:** Current Clipchamp free-tier export limits (1080p cap) and whether CapCut/DaVinci Resolve free tiers still export 4K without watermarks.

### R2-15 · iPhone alarms firing with no sound or vibration (iOS 27.3)
- **Pain point:** Alarms show "Ringing" but are silent; people oversleep. Snooze via button press can cancel an alarm.
- **Evidence:**
  - r/iphone — "iPhone 16 alarms randomly go off without ANY sound or vibration - alarm remains 'Ringing'" (16 Dec, 9 pts, 8 comments) https://reddit.com/r/iphone/comments/1ym8484 — selftext: 3–4 months on iOS 27.3, set 08:55/09:05/09:15, woke at 12:57; phone showed alarm as Ringing with no sound or vibration.
  - r/iphone — "Missing Alarms? I think I may found out why (in certain cases)" (17 Dec, 5 pts, 1 comment) https://reddit.com/r/iphone/comments/1ymp75g — user reports snoozing by pressing a button and the snoozed alarm not firing again.
  - Google News headlines: MacRumors 14 Sep "iOS 27 Finally Unlinks Alarm Volume From Your iPhone Ringer"; TechRadar 25 Jun "iPhone owners are blaming a 'silent alarm' problem for costing them jobs — but a fix is finally coming in iOS 27"; Engadget 7 Sep "How To Make Your iPhone's Alarm Ring At Full Volume Even When Your Calls Are Muted"; Popular Science 27 Oct "How to avoid the iPhone's notorious 'silent alarm' bug"
  - Other r/iphone Dec 16 support posts: "iPhone 15 Pro Max Night Mode", "Animations/scrolling stuttering fix", "iOS 27.3 App Crashes - iPhone 14" (12 comments) https://reddit.com/r/iphone/comments/1ym9ovm ; "Notifications not showing up on lockscreen" https://reddit.com/r/iphone/comments/1ymg6zg
- **Why common:** Years-long complaint that keeps resurfacing after every iOS release; fear of oversleeping drives saves/shares.
- **Signal:** STRONG (evergreen + fresh posts)
- **Title (43):** `Your iPhone Alarm Can Be Silent. Check This`
- **3-beat:**
  - Hook (8): "Your iPhone alarm can ring silently. Check this."
  - Payoff (≈65): "iOS 27 separated alarm volume from your ringer, but iPhone users still report alarms showing Ringing with no sound or vibration. So open Settings, Sounds and Haptics, and raise the Ringtone and Alerts slider. Then open Clock, edit your alarm, and check its volume. Also check that snooze doesn't silently cancel it. Test it tonight."
  - Loop (8): "Follow so your alarm actually wakes you up."
- **Theme / palette:** `scrapbook` / `rose` — bedtime/polaroid mood.
- **Closest existing script:** 059 "3 Phone Camera Settings You Should Turn Off" (iPhone settings, different); 051 charging myths.
- **Verify:** Exact iOS 27.3 UI: where alarm volume lives vs Ringtone & Alerts slider, and whether the alarm ringtone is tied to the ringer. User-reported snooze behaviour is anecdotal ("in certain cases"). Test on a real iPhone before filming.

### R2-16 · Android 18 could block spam by area code / prefix
- **Pain point:** Spam calls and texts from lookalike numbers; blocking one number at a time is useless.
- **Evidence:**
  - r/android — "Android 18 could finally let you block spammers by area code or prefix" (14 Dec, 330 pts, 76 comments) https://reddit.com/r/android/comments/1ykpl5v
  - Related r/android signals: "OwnYourPhone - a group pushing for international legal protections against companies dictating what we can and cannot do with our phones" (16 Dec, 406 pts, 23 comments) https://reddit.com/r/android/comments/1ymkdxo ; "Android's file picker is finally getting a Material 3 Expressive redesign" (16 Dec, 99 pts, 16 comments) https://reddit.com/r/android/comments/1ymd3fg
- **Why common:** Spam calls are universal; the feature is not shipped yet, so "how do I do this now" searches will spike.
- **Signal:** MEDIUM (leak/rumour; strong engagement)
- **Title (38):** `Android 18 May Block Spam by Area Code`
- **3-beat:**
  - Hook (8): "Android may soon block spam by area code."
  - Payoff (≈62): "Reports say Android 18 could finally let you block callers and texts by area code or phone number prefix. That's huge if spammers always use the same first digits. It isn't available yet, so don't go looking for it today. On current Android, open your Phone app, tap the three dots, Settings, Blocked numbers, and block known spam while you wait."
  - Loop (8): "Follow for Android settings that protect your phone."
- **Theme / palette:** `neon` / `green` — futuristic "coming soon".
- **Closest existing script:** 047 "Turn Off This Phone Setting Right Now" (ad ID; phone privacy).
- **Verify:** It is a rumour/leak, not a shipped feature — keep "may/could" in the title and script. The Phone app path differs on Samsung/Xiaomi; check before showing screen recording.

### R2-17 · ChatGPT Chat+Work merge: one usage pool, 5-hour limits draining fast
- **Pain point:** After OpenAI merged Chat and Work (and shares usage with Codex), Plus subscribers burn their 5-hour limit on ordinary chats; users are furious and switching.
- **Evidence (all r/ChatGPT, 17 Dec):**
  - "Used up my entire 5 hour limit shopping for a camera lens. Haven't even touched Codex today lol" — 59 pts, 48 comments https://reddit.com/r/ChatGPT/comments/1ymsqoe — selftext: asked "6.3 Astra" about a camera lens, 5–6 follow-ups, whole 5-hour limit gone; on the $20 plan.
  - "71 word reply took 14%" — 14 pts, 15 comments https://reddit.com/r/ChatGPT/comments/1ymsdj3
  - "The merge of chat mode and work mode is terrible" — 15 pts, 6 comments https://reddit.com/r/ChatGPT/comments/1ymryjh — selftext: "worrying that my regular chat would leave me run out of usage for my weekend coding project."
  - "I thought y'all were exaggerating. You were not." — 6 pts, 30 comments https://reddit.com/r/ChatGPT/comments/1yms22u
  - "officially switched back to claude" — 8 pts, 3 comments https://reddit.com/r/ChatGPT/comments/1ymrb9f ; "With the new update, what are good alternatives to ChatGPT?" — 4 pts, 3 comments https://reddit.com/r/ChatGPT/comments/1ymrhpm ; "ChatGPT updates are becoming something to dread, not look forward to." — 18 pts, 4 comments https://reddit.com/r/ChatGPT/comments/1ymrrul
  - Broader thread: "What the F*** are we doing" — 101 pts, 51 comments https://reddit.com/r/ChatGPT/comments/1ymrdl0
- **News headlines (Google News RSS):** PCMag 1 Dec "ChatGPT's Work and Chat Merger Is Not Going Down Well With Users"; Neowin 15 Dec "OpenAI merges Chat and Work into a single ChatGPT experience"; Startup Fortune 31 Oct "OpenAI Will Make ChatGPT Work and Codex Share One Usage Pool in December".
- **Why common:** It hit the default ChatGPT experience for every free/Plus user in mid-December; visceral, measurable ("71 word reply took 14%").
- **Signal:** STRONG (very timely)
- **Title (41):** `Why Your ChatGPT Limit Vanished This Week`
- **3-beat:**
  - Hook (7): "Your ChatGPT limit vanished after six messages."
  - Payoff (≈64): "It's probably not you. OpenAI merged Chat and Work into one experience, and reports say the usage pool now shares with Codex. Users on the twenty dollar plan say a few ordinary chats drained their five-hour limit. So check your usage meter first, batch your heavy work into one session, and keep a free backup like Gemini or Claude for quick questions."
  - Loop (8): "Follow before your next chat burns your limit."
- **Theme / palette:** `terminal` / `magenta` — AI-console look.
- **Closest existing script:** 023 "5GB. Free. Can This AI Beat ChatGPT?" (free AI alternative) — good follow-up/sequel; 022/067 local AI.
- **Verify:** Official OpenAI mechanics (one merged experience, shared pool with Codex, 5-hour/weekly limits per plan). The "6 messages / 71 words = 14%" numbers are user anecdotes. Don't name internal model codenames ("6.3 Astra") as fact; say "reports" and check current plan limits before publishing.

### R2-18 · A 2016 GPU runs Qwen4 35B at ~30 tokens/sec on old hardware
- **Pain point / surprise:** People assume local AI needs a new $1,500 GPU; a Redditor ran a 35B mixture-of-experts model on a GTX 1070 8 GB + 16 GB DDR4 + i5-6500.
- **Evidence:**
  - r/LocalLLaMA — "I've actually managed to run qwen4 35b on gtx 1070 8gb + 16gb ddr4 with around 30 tok/s" (16 Dec, 37 pts, 31 comments) https://reddit.com/r/LocalLLaMA/comments/1ymhtdn — selftext: "256 nvme drive from a steam deck and i5 6500. 30-23 tok/s on 32k context (starts with 30 and drops to 23 with context full). Vision enabled on CPU… On decade old hardware." Used `tandem.cpp`, a llama.cpp fork (https://github.com/ewhacc/tandem.cpp).
  - r/LocalLLaMA — "llama.cpp v1.2.0 released!" (16 Dec, 174 pts, 26 comments) https://reddit.com/r/LocalLLaMA/comments/1ymkpxl
  - r/LocalLLaMA — "Qwen4 35B-A3B vs Qwen 3.8 Flash Next - how do they compare?" (17 Dec, 29 pts, 46 comments) https://reddit.com/r/LocalLLaMA/comments/1ymp53a ; "Qwen4 death loop?" (16 Dec, 28 pts, 52 comments) https://reddit.com/r/LocalLLaMA/comments/1ymdxeb
  - r/LocalLLaMA — "We served DeepSeek V4 Pro (1.6T) across 11 GPUs…" (16 Dec, 400 pts, 46 comments) https://reddit.com/r/LocalLLaMA/comments/1ymnxkb (context: local AI is mainstream on this sub)
- **Why common:** Local AI + RAM crunch: old GPUs and system RAM are the cheap way in. "Will my PC run this model?" is the most common beginner question.
- **Signal:** MEDIUM-STRONG (one detailed, credible report + active Qwen4 discussion)
- **Title (33):** `A 2016 GPU Runs This 35B AI Model`
- **3-beat:**
  - Hook (9): "This 2016 graphics card runs a 35B AI model."
  - Payoff (≈66): "A Reddit user ran Qwen4 35B on a GTX 1070 with 8 gigabytes of video memory, 16 gigabytes of DDR4, and an i5 6500, at around 30 tokens per second using a llama.cpp fork. Why? Qwen4 35B is a mixture of experts model, so only a small slice runs at once while the rest streams from system RAM. Your old PC isn't useless for AI."
  - Loop (9): "Follow to run free AI on what you own."
- **Theme / palette:** `terminal` / `lime` — hacker-console "old hardware, new trick".
- **Closest existing script:** 022 "Run Big AI Models on Your Laptop For Free", 067 "Free AI on Your PC: Check These 3 Numbers First" — same cluster; new angle is "old desktop GPU + DDR4, MoE offload". Avoid repeat of the "3 numbers" framing.
- **Verify:** The exact model variant (Qwen4 35B-A3B), the fork's name/status, and whether this is reproducible today. One user's result — say "a Reddit user", not "you will get 30 tok/s".

### R2-19 · Windows 10 Defender crashing / "outdated" warnings — don't panic (or pay for antivirus)
- **Pain point:** Windows 10 holdouts see Defender crash or claim it's outdated; some suspect older Intel CPUs are being dropped.
- **Evidence:**
  - r/Windows10 — "PSA: Don't panic if your windows defender keeps crashing or saying its outdated." (13 Dec, 64 pts, 17 comments) https://reddit.com/r/Windows10/comments/1yk4k4v
  - r/Windows10 — "Defender seems to have abandoned support for old Intel Processors" (11 Dec, 16 pts, 16 comments) https://reddit.com/r/Windows10/comments/1yi4cdk
  - r/Windows10 — "Windows 10 doesn't support TLS 1.3, so is Win10 screwed once 1.2 is deprecated?" (3 Dec, 105 pts, 42 comments) https://reddit.com/r/Windows10/comments/1yc6spc ; "Okay Real talk, and advice for my situation" (7 Dec, 12 pts, 42 comments) https://reddit.com/r/Windows10/comments/1yf2pmf
  - r/WindowsHelp — "How to permanently disable the 'Review files that Microsoft Defender will send to Microsoft' notification?" (16 Dec, 7 pts, 5 comments) https://reddit.com/r/WindowsHelp/comments/1ym4ksm
  - Broader: r/Windows10 "Just buy a Copilot+ PC…" (6 Dec, 69 pts, 22 comments) https://reddit.com/r/Windows10/comments/1ye8yt2 ; Windows Latest 6 Dec "Just buy a Copilot+ PC, Microsoft tells Windows 10 users who decline Windows 11, even as RAM prices soar…"
- **Why common:** Windows 10 is in its extended-security era; users are worried and primed to buy antivirus they don't need.
- **Signal:** MEDIUM
- **Title (44):** `Windows 10 Defender Is Crashing. Don't Panic`
- **3-beat:**
  - Hook (8): "Windows 10 users: your Defender may look broken."
  - Payoff (≈58): "A Windows 10 PSA this month says don't panic if Defender keeps crashing or says it's out of date. Some users suspect it hits older Intel processors too. So before you buy third-party antivirus, install all pending Windows updates, restart, and open Windows Security to see if the warning clears. If Defender keeps failing, check that definition updates are still arriving through Windows Update."
  - Loop (9): "Follow for Windows 10 fixes as support winds down."
- **Theme / palette:** `magazine` / `yellow` — classic "PSA / news bulletin" cover.
- **Closest existing script:** 060 "The Best Free Antivirus Is Already Installed" (same conclusion; this is a Win10-specific update-angle sequel).
- **Verify:** The PSA selftext wasn't retrieved (rate limit) — read the full post before scripting. "Old Intel CPUs" is a user suspicion, not confirmed by Microsoft. Don't state Windows 10 end-of-support dates without checking current ESU terms.

### R2-20 · "No signal" on monitor while the PC is clearly on
- **Pain point:** PC powers on, fans spin, monitor says No Signal; users reseat cables and panic about a dead GPU.
- **Evidence (recurring low-score help posts; recurrence is the signal):**
  - r/techsupport — "Monitor showing 'no signal' when PC is on, but monitor and cable are fine" (16 Dec, 2 pts, 6 comments) https://reddit.com/r/techsupport/comments/1ymm9hm
  - r/techsupport — "Computer worked a few hours ago, now when I turn it on it doesn't seem to boot in a way the HDMI detects?" (16 Dec, 5 comments) https://reddit.com/r/techsupport/comments/1ymeg7m
  - r/techsupport — "Just turned on my pc and started hearing a loud sound…" (16 Dec, 10 comments) https://reddit.com/r/techsupport/comments/1ymbt5s ; "I reset my pc and now it's stuck ):" (16 Dec, 9 comments) https://reddit.com/r/techsupport/comments/1ymmk7p
  - r/WindowsHelp — "This has been happening a lot to my windows 11 recently… Black screen with a stop code" (16 Dec, 2 comments) https://reddit.com/r/WindowsHelp/comments/1ymawe9 ; "BitLocker Recovery Loop; missing volumes" (16 Dec, 3 comments) https://reddit.com/r/WindowsHelp/comments/1ylvq8k
- **Why common:** Multiple variants of the same "no display" question show up in a single day on r/techsupport and r/WindowsHelp.
- **Signal:** MEDIUM (frequency-based; individual scores are low)
- **Title (43):** `No Signal on Your Monitor? Check This First`
- **3-beat:**
  - Hook (10): "Your monitor says no signal, but your PC is on."
  - Payoff (≈58): "Check the cable first. Is it plugged into your graphics card, not the motherboard? Reseat it at both ends and check the monitor's input source. Next, press Windows, Ctrl, Shift and B together to restart the graphics driver. Still nothing? Hold the power button to shut down, unplug power for thirty seconds, and boot again."
  - Loop (9): "Follow for the fixes to try before you panic."
- **Theme / palette:** `blueprint` / `blue` — troubleshooting "wiring diagram".
- **Closest existing script:** 052 "The 10-Second Fix for a Frozen PC" also uses Windows+Ctrl+Shift+B — keep this one focused on cable/input/driver/boot order, or skip if it feels too close.

---

## Watchlist — weaker or partial signals (no full scripts yet)

| Topic | Evidence | Why not promoted / note |
|---|---|---|
| 4 sticks of DDR4 stuck at 2666 MHz on a 5800X3D | r/buildapc new post 16 Dec, 26 pts, 26 comments (no link captured) | Classic memory-controller/DIMM-config issue, worth a `blueprint` explainer if it recurs. |
| Android "Other files" eating 70 GB+ on OnePlus (OxygenOS 15) | r/AndroidQuestions, 16 Dec, 1 pt, 0 comments https://reddit.com/r/AndroidQuestions/comments/1ym7wyl | WEAK single post; "Other storage on Android" is a known evergreen pain but needs more evidence. |
| Android battery draining fast | r/AndroidQuestions, 16 Dec, 1 pt, 11 comments https://reddit.com/r/AndroidQuestions/comments/1ym60g1 | WEAK; recurring question, no strong post this month. |
| USB-C cable confusion (Anker vs Belkin; durability, heat, fast charging) | r/AndroidQuestions, 16 Dec, 8 pts, 7 comments https://reddit.com/r/AndroidQuestions/comments/1ymc2sh | WEAK; overlaps our USB scripts 004/053. |
| Small phones ("Wish they were still this small") | r/iphone, 16 Dec, 295 pts, 116 comments https://reddit.com/r/iphone/comments/1ymf3vy | High engagement but no how-to payoff. Could be an opinion/engagement Short. |
| iOS 27.3 crashes / lock-screen notifications missing | r/iphone, 16 Dec, 12 comments https://reddit.com/r/iphone/comments/1ym9ovm ; https://reddit.com/r/iphone/comments/1ymg6zg | Fresh, low score; monitor for a pattern. |
| Local AI runner/model FUD (Strata vs llama.cpp; "Qwen4 death loop?") | r/LocalLLaMA, 16 Dec, 81 pts/66 comments https://reddit.com/r/LocalLLaMA/comments/1ymcmhz ; 28 pts/52 comments https://reddit.com/r/LocalLLaMA/comments/1ymdxeb | Niche; goodYouTube long-form, hard to compress into 30 s. |
| Xbox Mode on PC: does it actually boost performance? | r/Windows11, 15 Dec, 133 pts, 44 comments https://reddit.com/r/Windows11/comments/1ylnpvf | Open question with no community verdict in the title; needs testing before scripting. Strong candidate for next research round. |
| "Uninstalling apps via the Start menu" wish | r/Windows11, 13 Dec, 199 pts, 73 comments https://reddit.com/r/Windows11/comments/1yjhuo7 | Feature request/Wishlist, not a fix; could fuel an engagement/opinion Short. |
| Energy Saver needs an extra click on laptops | r/Windows11, 14 Dec, 81 pts, 32 comments https://reddit.com/r/Windows11/comments/1yknarw | Small UX annoyance; could piggyback on battery-related Shorts. |
| External SSD won't eject → turn off a Windows setting | r/WindowsHelp, 16 Dec, 3 pts, 2 comments https://reddit.com/r/WindowsHelp/comments/1ylxek8 | WEAK, but very Short-friendly "one setting fixes X" format. Read the post to identify the setting. |
| Free/open-source offline tools replacing subscriptions | r/software, 16 Dec: offline transcription 2 pts https://reddit.com/r/software/comments/1ymkm3n ; Android-to-PC backup 10 pts https://reddit.com/r/software/comments/1ym0hnn ; "switching to open-source alternatives" https://reddit.com/r/software/comments/1ylyu3f | Sub is dominated by self-promo; still validates the free-tool listicle format (033). |
| Phone price anxiety: Snapdragon 8 Elite Gen 6 leak up to $350; refurbished memory in phones | r/android, 15 Dec, 403 pts/151 comments https://reddit.com/r/android/comments/1yltmmk ; 109 pts/13 comments https://reddit.com/r/android/comments/1yljcjt | News, not a fix. Useful context for R2-11. |
| LG TV detects tests and only fixes motion for Rtings | r/gadgets, 15 Dec, 16,144 pts, 837 comments https://reddit.com/r/gadgets/comments/1ylkog3 | Huge but it's a review scandal, not a quick win. |
| Apple halts watch AI conversation-recording features | r/gadgets, 16 Dec, 1,338 pts, 170 comments https://reddit.com/r/gadgets/comments/1ym5h3x | Privacy news, no actionable tip yet. |

---

## Myths and misconceptions we could correct (accurate only)

1. **"Windows 11 has no ads."** Ads/recommendations appear in several places (Start menu recommendations, lock screen tips, notification suggestions, new Outlook between emails, Weather app while scrolling, Edge feeds). Some people genuinely never see them because of region, rollout, or settings they already changed. Evidence: r/Windows11 "I'm no liar! Where are the ads??" (325 pts, 723 comments, 15 Dec) and Windows Latest 14–15 Dec. *Verify exact toggle names before showing paths.*
2. **"Task Manager shows my real CPU speed."** After the November/December 2026 Windows 11 updates, Task Manager can misreport the CPU clock as far too low; Microsoft confirmed it's a reporting bug and the PC is not actually throttled. Sources: Windows Latest (11, 14 Dec), PCWorld (15 Dec), Tom's Hardware (12 Dec), XDA (12 Dec).
3. **"Free Windows Mail just became Outlook."** Windows Mail was free; the replacement new Outlook for Windows shows ads, and removing them is reported to cost $1.99/month. Classic Outlook, meanwhile, is now supported to at least 2035 — the "Classic Outlook is dead" panic is wrong. Sources: r/Windows11 (350 pts and 272 pts, 15–16 Dec), Windows Latest (15–16 Dec).
4. **"ViVeTool Disable is a clean undo."** Flipping hidden feature flags off can remove features that had already officially rolled out to your PC. Source: r/Windows11 "Warning about vivetool!!!" (42 pts, 54 comments, 15 Dec).
5. **"Windows Search is just a WebView2 wrapper."** The rebuilt taskbar Search rolling out with December's Patch Tuesday uses WinUI and drops WebView2, and measured about 26 MB RAM in Windows Latest's testing (14 Dec). The 73-pt "Why do we need WebView 2 in search?" thread describes the old build.
6. **"You need an expensive GPU to run a capable local AI model."** A Redditor ran Qwen4 35B-A3B on a GTX 1070 8 GB + 16 GB DDR4 + i5-6500 at ~23–30 tokens/sec using a llama.cpp fork, because mixture-of-experts models stream most weights from system RAM. One user's setup, not a guarantee — say "can run", not "runs at 30 tok/s for everyone". Source: r/LocalLLaMA (16 Dec).
7. **"Uninstalling OneDrive undoes the folder redirect."** OneDrive folder backup relocates Pictures/Documents/Desktop under OneDrive; you have to stop backup in OneDrive settings first, then move the folder back via Properties > Location. Source: r/Windows11 "Dealing with onedrive is torture" (12 Dec).
8. **"SSD '45% off' means a good deal."** Redditors noted a 2TB Samsung SSD's "discount" is measured against a list price that didn't exist last year. Better metric: price per terabyte vs price history. Also reported: DDR5 spot prices fell ~7% in 30 days (r/pcmasterrace, 2,221 pts) — market direction is contested, so say "reported".
9. **"The next Windows will need a brand-new PC."** The reported new requirement is UEFI firmware (legacy BIOS/CSM dropped) plus removal of bypass code — different from the TPM/CPU rules people associate with Windows 11. PCs already booting in UEFI mode may be unaffected. Source: r/Windows11 (875 pts, 14 Dec), Windows Latest (16 Dec). *Verify Microsoft's official requirement wording.*
10. **"iPhone silent alarms are always a hardware bug."** iOS 27 finally separated alarm volume from ringer volume (MacRumors, 14 Sep 2026), and users still report silent/vibrate-less alarms on iOS 27.3. Check Ringtone & Alerts volume and the alarm's own volume; a user also reports button-press snoozing silently cancelling some alarms ("in certain cases"). Sources: r/iphone (16–17 Dec), MacRumors/TechRadar headlines. *Test on a device before stating exact UI paths.*
11. **"ChatGPT limits only punish heavy coders."** After the Chat + Work merge, ordinary chats count against the same pool as work/Codex, per reports and user posts — a $20 user says 5–6 messages drained the 5-hour limit. Anecdotal numbers; the merge itself is confirmed by PCMag/Neowin headlines.
12. **"Android 18 area-code spam blocking is here."** It is a report that Android 18 "could" add it (r/android, 14 Dec, 330 pts) — not shipped. Keep "may/could" in any Short.

---

## Sources checked

**Reddit archive (Arctic Shift API, fetched 17 Dec 2026):**
- r/Windows11 — top 100 posts, 17 Nov–17 Dec (scores 875, 700, 350, 343, 325, 272, 199, 170, 134, 133 …); selftexts read for 1yl50km, 1yjd34y, 1yl9zfk, 1ymc4ao.
- r/Windows10 — 100 posts, 17 Nov–17 Dec (top: 158, 105, 74, 69, 64, 60, 59 …).
- r/pcmasterrace — newest 100 posts (15–17 Dec) + title keyword search `RAM` over 30 days (top: 9,032 / 4,661 / 2,482 / 2,221 / 878 / 663 / 464).
- r/buildapc — newest 100 posts (16–17 Dec; help/upgrade questions, scores ≤ 26).
- r/techsupport — newest 100 posts (16 Dec; scores low, repeat topics).
- r/WindowsHelp — newest 50 posts (7 days); r/AndroidQuestions — newest 50 posts (14 days).
- r/android — newest 100 posts (14–16 Dec; top: 413, 406, 403, 330, 292, 214, 193, 183 …).
- r/iphone — newest 100 posts (16–17 Dec; top: 295, 83, 22 …); selftexts for 1ym8484, 1ymp75g, 1ymf3vy.
- r/ChatGPT — newest 100 posts (17 Dec; top: 516, 101, 59, 22, 21, 18, 16, 15, 14 …); selftexts for 1ymsqoe, 1ymryjh, 1yms22u.
- r/LocalLLaMA — newest 100 posts (16–17 Dec; top: 400, 259, 174, 125, 82, 81, 68 …); selftext for 1ymhtdn.
- r/software — newest 100 posts (16–17 Dec; self-promo heavy, scores ≤ 24).
- r/gadgets — 45 posts, 14 days (top: 16,144 LG TV; 4,129 Lego; 1,338 Apple watch; 961 iPhone Duo; 669 Shield 2).
- Endpoints: `https://arctic-shift.photon-reddit.com/api/posts/search` and `/api/posts/ids` (docs: `https://raw.githubusercontent.com/ArthurHeitmann/arctic_shift/master/api/README.md`).

**Google News RSS queries (17 Dec 2026; headlines/sources/dates used, not full text):**
- "Windows 11 bug when:30d" — TechRadar 4 Dec, The Register 20 Nov & 14–15 Dec, MakeUseOf 11 Dec, XDA 12 Dec, Tom's Hardware 12 Dec, PCWorld 15 Dec, Windows Latest 11–12 Dec, Notebookcheck 10 Dec, gHacks 13 Dec, Computing UK 15 Dec, Wccftech 9 Dec & 12 Dec, BleepingComputer 20 Nov, ZDNET 8 Dec, Windows Central 25 Nov, Tom's Hardware 19 Nov.
- "ChatGPT work mode chat merge backlash" — Neowin 15 Dec, PCMag 1 Dec, Startup Fortune 31 Oct.
- "Secure Boot certificate expired Windows 11 boot loop" — TweakTown 31 Oct, Computerworld 26 May, PCWorld 13 Jul, Windows Latest 17 Oct, ZDNET 24 Jun, XDA 6 Mar; plus Windows Latest headline "Microsoft: Don't panic if you missed the Windows 11 Secure Boot update…".
- "iPhone alarm not ringing iOS 27" — MacRumors 14 Sep, TechRadar 25 Jun, Engadget 7 Sep, Popular Science 27 Oct, BGR 13 Jun.
- "Outlook ads $1.99 remove ads" — Windows Latest 15 Dec, NeoTeo 16 Dec, gHacks 2 Feb & 23 Aug.
- "Windows 11 Task Manager CPU speed bug" — PCWorld 15 Dec, Tom's Hardware 12 Dec, Windows Latest 12 Dec, The Register 15 Dec, XDA 12 Dec, Ubergizmo 14 Dec.

**Direct fetches:**
- `https://www.windowslatest.com/` (17 Dec 2026) — article summaries for 13–17 Dec: Classic Outlook support to 2035; unsupported PC/UEFI mandate for 27H2; new Outlook ads ($1.99/mo); Weather app ads; WinUI web-app RAM measurements (Outlook ≤636 MB, Teams ~1 GB, Weather >1.2 GB); modern taskbar Search (~26 MB, WinUI, no WebView2, brightness/Bluetooth/dark mode toggles); Task Manager CPU clock bug (no fix as of 14 Dec); Clipchamp 4K export paywall; Microsoft "Windows runs on WinUI" video.

**Blocked / unusable (noted for transparency):** `reddit.com` HTML & JSON (403), `old.reddit.com`, `api.reddit.com`, DuckDuckGo HTML (captcha), Mojeek (captcha), Bing (irrelevant results), PCMag/Neowin direct (403), Google News RSS bursts (intermittent 429), `websearch` tool (429/402). No quotes or links were invented; anything not directly fetched is cited as a headline with outlet and date.
