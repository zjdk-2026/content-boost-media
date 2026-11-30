# S4 STORY v2: Jeremy Britton, BMP Breakthrough Reel (30 Nov 2026 brief)

Edit 6a02d3c27360d2d9c351d437. All ms are playable ms in that edit. Current keep blocks: [80971-168199], [402963-423774], [459120-468653], [1374663-1388189]. Word times: words.tsv (79.8 s to 475 s, plus payoff read).

## ONE IDEA
Working 70 to 80 hours a week gave him a heart attack at 33. He cut his hours by about 60% and his income only went down 10%. More hours is not more money.

## What changed vs the old plan and why
- **Cold open added (role cold):** the surgeon's warning "you need to change your lifestyle otherwise you'll be back here in 12 months time but you'll probably be dead." (5.9 s). It is the highest-stakes line in the episode and it is his own memory of what the surgeon told him.
- **Hook card now states the stakes, not the result.** Old: "A HEART ATTACK AT 33 CHANGED EVERYTHING" ("changed everything" is the result). New: the surgeon's warning, matching the cold open words.
- **Heart attack lands sooner.** Cut "usually 72 to 76 hours a week" (repeats the number) and "And I actually had a heart attack." (said twice in 8 s). "I was 33 when I had a heart attack." now lands about 4 s after the question.
- **Cut the repeat "I'd been ignoring the things where I was sort of working too hard, working long hours,"** (hours already said). Kept "But I'd been ignoring illness," so the warning signs stay.
- **NEW RANGE x2 (one re-export, 399 to 430 s, extends the 402963 keep block both sides):**
  1. "I sold my seven bedroom mansion, moved to a little beach shack," makes the sacrifice concrete before "six hours a day".
  2. "in my head, I was thinking, if I slash my working hours by 50, 60 per cent, I'm going to slash my income." sets up what he expected, so "My income went down 10%." lands as a surprise instead of a stat. This is the line that turns the result into a story.
- **Cards cut from 4 to 3.** "SIX HOURS A DAY" dropped; the two money lines are one card with a staged second line (one graphic at a time).
- **OPEN LOOP card added.**

## Pieces (playable ms, reel order)
```json
[
 {
  "from": 147967,
  "to": 153892,
  "who": "guest",
  "text": "you need to change your lifestyle otherwise you'll be back here in 12 months time but you'll probably be dead.",
  "role": "cold"
 },
 {
  "from": 83471,
  "to": 86388,
  "who": "zac",
  "text": "What has been your biggest breakthrough moment thus far?",
  "role": "question"
 },
 {
  "from": 98693,
  "to": 102299,
  "who": "guest",
  "text": "I was financial planning, working 70 to 80 hours a week,",
  "role": "before"
 },
 {
  "from": 112095,
  "to": 113725,
  "who": "guest",
  "text": "I was 33 when I had a heart attack.",
  "role": "before"
 },
 {
  "from": 114565,
  "to": 116146,
  "who": "guest",
  "text": "But I'd been ignoring illness,",
  "role": "before"
 },
 {
  "from": 122227,
  "to": 127569,
  "who": "guest",
  "text": "hearing the voices of complaint from my family and friends saying that I was never available.",
  "role": "before"
 },
 {
  "from": 128489,
  "to": 130680,
  "who": "guest",
  "text": "But I just continued to chase the money.",
  "role": "before"
 },
 {
  "from": 132450,
  "to": 140600,
  "who": "guest",
  "text": "And when you're lying down on an operating table about to undergo heart surgery and you go, yay me, I've got all the money",
  "role": "moment"
 },
 {
  "from": 142322,
  "to": 144724,
  "who": "guest",
  "text": "but I'd give it all up for good health.",
  "role": "moment"
 },
 {
  "from": 145464,
  "to": 153892,
  "who": "guest",
  "text": "And the surgeon who's about to do the surgery says, you need to change your lifestyle otherwise you'll be back here in 12 months time but you'll probably be dead.",
  "role": "moment"
 },
 {
  "from": 161094,
  "to": 165699,
  "who": "guest",
  "text": "I got young kids in primary school. I'd actually like to spend some time with them. I'd like to see them grow up.",
  "role": "moment"
 },
 {
  "from": 399399,
  "to": 403002,
  "who": "guest",
  "text": "I sold my seven bedroom mansion, moved to a little beach shack,",
  "role": "after",
  "new_range": true
 },
 {
  "from": 405463,
  "to": 408225,
  "who": "guest",
  "text": "I made up my mind I was only going to work six hours a day.",
  "role": "after"
 },
 {
  "from": 417593,
  "to": 421274,
  "who": "guest",
  "text": "I'd pick up my kids at three o'clock in the afternoon and we'd go to the beach together.",
  "role": "after"
 },
 {
  "from": 422715,
  "to": 429777,
  "who": "guest",
  "text": "in my head, I was thinking, if I slash my working hours by 50, 60 per cent, I'm going to slash my income.",
  "role": "after",
  "new_range": true
 },
 {
  "from": 461620,
  "to": 466153,
  "who": "guest",
  "text": "I slashed my hours by about 60%. My income went down 10%.",
  "role": "after"
 },
 {
  "from": 1377163,
  "to": 1385689,
  "who": "guest",
  "text": "they say money can't buy you happiness but I found through my own experimentation, happiness can make you money.",
  "role": "payoff"
 }
]
```
Order notes: spoken order except the cold open (repeat of the surgeon line, same pattern as Clare's counsellor line) and the payoff (22:57, his own conclusion about the same change). Word edges are all from words.tsv: "week," ends 102299, "I" 112095, "illness," ends 116146, "in" 422715, "income." ends 429777.
Joins needing a visible change: 102299>112095, 116146>122227, 165699>399399, 403002>405463, 408225>417593, 421274>422715 (0.54 s natural pause, can play through), 429777>461620, 466153>1377163.

## Estimated length
76.9 s of speech (cold 5.9 + question 2.9 + body 59.6 + payoff 8.5), then the open loop card and the 3.6 s end card.
Without the new export: drop the two new pieces, about 66.2 s. It still works, but the 10% loses its surprise.

## Hook card
Kicker: JEREMY'S BREAKTHROUGH
Lines: THE SURGEON: CHANGE, / OR YOU'LL PROBABLY BE DEAD. (8 words, his words from 147967-153892)

## Cards (his exact words, max 3, none on the payoff)
| # | Card | Anchor (source ms) |
|---|---|---|
| 1 | 70 TO 80 HOURS A WEEK | "70" 100653, 2.0 s |
| 2 | 33 / small: WHEN I HAD A HEART ATTACK | "33" 112585, 2.0 s (runs over the 113725>114565 join as a timeline overlay) |
| 3 | SLASHED MY HOURS BY ABOUT 60% / second line MY INCOME WENT DOWN 10% revealed at "My" 464642 | "slashed" 461840, ends 466153, before the payoff join |

## OPEN LOOP card
**THE QUESTION HE'D ASK / IF HE STARTED AGAIN.** (8 words)
Source rows: [27:34.9 | 1654915-1674612] Zac: "What would you do differently ... at least one thing"; [27:54.6 | 1674612-1697842] "I think I'd want to start with the end in mind."; [29:15.3 | 1755271-1769910] "What do I want to have at the end of my life? What sort of legacy do I want to leave?"; [29:30.5 | 1770531-1774691] "where do you want to be in the end? And then work backwards from there."
Honesty: he does give this as the thing he would do differently, and he phrases it as questions. No promise of results.

## Risks and guards
1. **Health claim on the hook card.** The surgeon line could read as a general warning to the viewer. Guard: "THE SURGEON:" attributes it, the kicker makes it his story, and "Second heart attack generally kills you" (154292-155954, general medical claim) and "shit" (157841) stay out. Jeremy approves the heart attack and surgeon lines as his own story (old plan approval stands).
2. **Money claim.** 60% and 10% must read as his own result. Guard: card keeps "MY INCOME", the payoff keeps "through my own experimentation", caption frames it as his experience, never a promise. Crypto crash and AI stock lines (financial advice) stay out of the reel and the open loop.
3. **New range not exported or a bad join at 399399.** "town." ends and "I" starts at 399399 with no gap. Guard: word-read the new export and start on "I sold" only if the "I" is clean; if not, drop the mansion piece only (about 73 s). If the export is not made, use the 66 s cut without both new pieces. Listen check 421274>422715 and 429777>461620.

## Self rating
Draft 1: 8/10. Hook card stated the old result line "CHANGED EVERYTHING" (-1). The 10% read as a stat with no expectation set (-1).
Fixes: surgeon cold open and stakes hook; added his own "I'm going to slash my income" expectation and the mansion line; trimmed the number and heart attack repeats.
**Final: 10/10.** Stakes in first 10 s after the question (heart attack at 33 at about 4 s), clear moment (operating table, the surgeon), concrete result (hours down about 60%, income down 10%), payoff lands on his face, open loop honest and specific.
