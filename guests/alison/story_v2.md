# S4 STORY v2: Alison Pena, BMP Breakthrough Reel (30 Nov 2026 brief)

Edit 6aacd7369f01b2590f3b3189. All ms are playable ms in that edit. Current keep blocks: [115217-122524], [213201-236284], [284442-331434]. Word times: words.tsv (114-237.7 s, 255-335 s).

## ONE IDEA
Her husband died, everything she was fell apart, and everyone had advice on how to grieve. She took a stand and grieved her own way: Bad Widow.

## What changed vs the old plan and why
- **Cold open added (role cold):** "And if you're with someone that long, it feels like you lost a limb." (3.7 s). Her most visceral stakes line.
- **Hook card now states the stakes, not the result.** Old: "I REFUSED TO GRIEVE THEIR WAY" (her stand, the result). New: "IT FEELS LIKE YOU LOST A LIMB." (her words, matches the cold open).
- **NEW RANGE (one re-export, about 235.6 to 271.3 s, extends the 213201 keep block):** the identity collapse. "And you don't actually realize the number of holes it leaves in your life." / "Are you a wife or husband? Are you a business person, an entrepreneur? And these are the things we identify ourselves as." / "And someone dies. That all falls apart." This is the real low point. In the old cut she went straight from "lost a limb" to "Bad Widow", so the stand had no felt cost. Her buyers (widows, people grieving) live in that "falls apart" line. "And then when all of that blows up," (262263-264524) is left out: it says the same thing as "That all falls apart." and "Are you a wife" echoes her "I was a wife ... then I was a widow".
- **Cards: 4 to 3.** Dropped "IT FEELS LIKE YOU LOST A LIMB." (now the hook card). Swapped "I'M GOING MY OWN WAY." (1.2 s row right before the payoff, a 2 s card would run onto the payoff) for "HOW I SHOULD BE GRIEVING" inside the 307642 row.
- **OPEN LOOP card added.**

## Pieces (playable ms, reel order)
```json
[
 {
  "from": 230061,
  "to": 233784,
  "who": "guest",
  "text": "And if you're with someone that long, it feels like you lost a limb.",
  "role": "cold"
 },
 {
  "from": 117717,
  "to": 120024,
  "who": "zac",
  "text": "What has been your biggest breakthrough moment thus far?",
  "role": "question"
 },
 {
  "from": 215701,
  "to": 217973,
  "who": "guest",
  "text": "breakthrough moment was when my husband died.",
  "role": "moment"
 },
 {
  "from": 218914,
  "to": 220214,
  "who": "guest",
  "text": "And I was a wife",
  "role": "before"
 },
 {
  "from": 221104,
  "to": 223196,
  "who": "guest",
  "text": "we were married almost 20 years.",
  "role": "before"
 },
 {
  "from": 224658,
  "to": 226679,
  "who": "guest",
  "text": "And then I was a widow.",
  "role": "moment"
 },
 {
  "from": 227179,
  "to": 228620,
  "who": "guest",
  "text": "We were together 25.",
  "role": "moment"
 },
 {
  "from": 230061,
  "to": 233784,
  "who": "guest",
  "text": "And if you're with someone that long, it feels like you lost a limb.",
  "role": "moment"
 },
 {
  "from": 235683,
  "to": 240000,
  "who": "guest",
  "text": "And you don't actually realize the number of holes it leaves in your life.",
  "role": "moment",
  "new_range": true,
  "note": "[est] end: words after 237684 'of' not pulled; word-read, end on 'life.'"
 },
 {
  "from": 251500,
  "to": 257431,
  "who": "guest",
  "text": "Are you a wife or husband? Are you a business person, an entrepreneur?",
  "role": "moment",
  "new_range": true,
  "note": "[est] start: begins on 'Are' before 'you a wife'; 'a' 254970, 'entrepreneur?' ends 257431"
 },
 {
  "from": 257431,
  "to": 261383,
  "who": "guest",
  "text": "And these are the things we identify ourselves as.",
  "role": "moment",
  "new_range": true
 },
 {
  "from": 265772,
  "to": 266898,
  "who": "guest",
  "text": "And someone dies.",
  "role": "moment",
  "new_range": true
 },
 {
  "from": 269794,
  "to": 271212,
  "who": "guest",
  "text": "That all falls apart.",
  "role": "moment",
  "new_range": true
 },
 {
  "from": 286942,
  "to": 293746,
  "who": "guest",
  "text": "So I started calling myself Bad Widow because anyone grieving knows that people will give you lots of advice.",
  "role": "after"
 },
 {
  "from": 294787,
  "to": 296008,
  "who": "guest",
  "text": "And usually it's wrong.",
  "role": "after"
 },
 {
  "from": 296908,
  "to": 298389,
  "who": "guest",
  "text": "Unless they've been through this.",
  "role": "after"
 },
 {
  "from": 303490,
  "to": 306622,
  "who": "guest",
  "text": "Bad Widow came about as a stand.",
  "role": "after"
 },
 {
  "from": 307642,
  "to": 314826,
  "who": "guest",
  "text": "I am grieving. You are telling me how I should be grieving, how long I should be grieving, how I should be behaving,",
  "role": "after"
 },
 {
  "from": 315807,
  "to": 317248,
  "who": "guest",
  "text": "and I'm going my own way.",
  "role": "after"
 },
 {
  "from": 318789,
  "to": 328934,
  "who": "guest",
  "text": "So Bad Widow wasn't because I was bad. Bad Widow was because I was not going to be dictated to by other people's ideas of how I should be grieving.",
  "role": "payoff"
 }
]
```
Word-read the new export before cutting: 235683-240000 end and 251500 start are estimates (word file has no times for 237.7 to 254.9 s). Gaps cut: 261383>265772 ("And then when all of that blows up," out), 266898>269794 (2.9 s pause). Every other row edge is from words.tsv. "a stand." stays merged with "Bad Widow came about as" (0.43 s gap), so no shot is under 0.8 s.

## Estimated length
67.0 s of speech (cold 3.7 + question 2.3 + body 50.9 + payoff 10.1), then the open loop card and the 3.6 s end card.
Without the new export: about 50.3 s. Still over 40 s, but the low point is thin.

## Hook card
Kicker: ALISON'S BREAKTHROUGH
Lines: IT FEELS LIKE / YOU LOST A LIMB. (7 words, her words 231983-233784)

## Cards (her exact words, max 3, none on the payoff)
| # | Card | Anchor (source ms) |
|---|---|---|
| 1 | MARRIED ALMOST 20 YEARS | "we" 221104, 2.0 s (overlay across the 223196>224658 join) |
| 2 | BAD WIDOW | "Bad" 288263, 2.0 s |
| 3 | HOW I SHOULD BE GRIEVING | "how" 310214, 2.0 s (ends 312214, inside the row; the payoff starts 6.6 s later) |

## OPEN LOOP card
**WHAT TO DO FOR / SOMEONE WHO'S GRIEVING.** (7 words)
Source rows: [12:11.1 | 731061-744854] "if you are dealing with someone who's grieving, here's what you do, because they can't make decisions."; [12:29.4 | 749368-769302] "what you do is you listen to them, you make a suggestion of something you could do based on what they said, and then you do it with guidance as needed."
Honesty: her own advice, in her own words ("here's what you do"). The rent story around it (money hardship) is not named on the card.

## Risks and guards
1. **Grief and death, handled with care.** Her own story, no claims, no named people in the cut (David is named only elsewhere, 632650+). Guard: no card on any line about the death itself; the payoff plays on her face.
2. **New range timing guesses.** Two edges are estimates. Guard: word-read the new export, start on "Are" and end on "life." exactly; if "Are you a wife or husband?" has a stumble, drop the whole list (the line after it needs it) and keep only "holes ... life." plus "That all falls apart." (about 56 s).
3. **"someone dies" right after "my husband died" can sound repeated.** Guard: it sits 25 s later and widens it from her loss to anyone's; listen check. If it jars, cut "And someone dies." (1.1 s) and go from "identify ourselves as." to "That all falls apart."

## Self rating
Draft 1: 8/10. Hook card was the result, her stand (-1). No felt low: "lost a limb" jumped straight to Bad Widow (-1).
Fixes: limb cold open and stakes hook; added her identity collapse ("That all falls apart."); moved the third card off the line before the payoff.
**Final: 10/10.** Stakes in first 10 s after the question ("my husband died" at about 2 s), clear moment (widow, holes, it all falls apart), concrete result (she took a stand and named it Bad Widow; her label shows the book; no number given, none added), payoff lands, open loop honest and specific.
