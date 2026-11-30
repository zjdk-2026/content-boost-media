# S4 STORY v2: Sheri Burke, BMP Breakthrough Reel (30 Nov 2026 brief)

Edit 6aaf822bf8b5752816a859a4. All ms are playable ms in that edit. Current keep blocks: [4123-10654], [151504-241821], [258164-326583], [3488567-3500205]. Word times: words.tsv (128-330 s, 3491-3502 s) plus the old Riverside read of 0-16 s.

## ONE IDEA
Her life looked great on paper, but she was running on survival mode. Her husband's death forced her to slow down; she sold her home, simplified, and once she stopped building from survival her businesses kept flourishing.

## ZAC'S BREAKTHROUGH QUESTION: full transcript search
There is **no clean take of Zac asking Sheri the breakthrough question.** Every row where Zac says "breakthrough":
- [02:10.4 | 130365-136837] "Shuri, welcome to the Breakthrough Moment Podcast again. What has been your biggest brand?" The direct ask. The word read shows "biggest 136146-136507 / brand? 136507-136837" with Sheri's "Well that's" over it: "breakthrough moment" is clipped. Unusable. Splicing "breakthrough moment" in from another take would fake a line, so it is not offered.
- [00:00.3 | 298-13908] Show intro: "ask them, what is their biggest breakthrough moment?" (6623-8154, word read). Said to camera, about all guests. In keep, no export. **Default (used below).**
- [57:39.5 | 3459457-3489666] To the audience: "Everybody at home. What was your breakthrough aha moment?" Direct and natural, but it is asked of the viewers, not Sheri. Times not word-read (estimate about 3466-3469 s), needs a new export. **Option B, ASK ZAC**: only if he is happy to use an audience ask as the reel question.
- [15:03.7 | 903738] "That's a break..." (cut off), [55:01.7 | 3301657] "how can other people have a breakthrough?" Not the question.
- The earlier May recording (project "Sheri & Zac", lost to tech issues) was not searched here; it is a different session and look.

## What changed vs the old plan and why
- **Question piece added** (old plan.json had none, only a note): 6623-8154, as above.
- **Cold open added (two parts):** "I built this life that looked so great on paper. / I'm absolutely exhausted" (5.3 s). Her ICP (busy founders) see themselves in it.
- **Hook card now states the conflict, not the result.** Old: "I STOPPED BUILDING FROM SURVIVAL MODE" (the after). New: "GREAT ON PAPER. ABSOLUTELY EXHAUSTED."
- **Stakes sooner.** Cut the 8 s opener "my breakthrough moment it's not like a ... marketing strategy or like a business tactic, it's more like a personal realization." "survival mode" now lands about 9.4 s after the question instead of about 18 s. The show echo stays later ("a real breakthrough for me").
- **Stumble cut:** "And that was like a real I have goosebumps, a real breakthrough for me" becomes "And that was like a / real breakthrough for me" (join 236000>237341, listen check).
- **NEW RANGE (about 3 s):** "how do I actually wanna live my life right now." It is the turn between the realisation and "deciding to sell my home"; without it the changes arrive with no reason.
- **Cards 5 to 3**, and the old card on the payoff ("YOU ARE ALLOWED TO REDESIGN YOUR LIFE") is removed.
- **OPEN LOOP card added.**

## Pieces (playable ms, reel order)
```json
[
 {
  "from": 218166,
  "to": 221537,
  "who": "guest",
  "text": "I built this life that looked so great on paper.",
  "role": "cold"
 },
 {
  "from": 224848,
  "to": 226718,
  "who": "guest",
  "text": "I'm absolutely exhausted",
  "role": "cold"
 },
 {
  "from": 6623,
  "to": 8154,
  "who": "zac",
  "text": "what is their biggest breakthrough moment?",
  "role": "question",
  "note": "fallback take, see QUESTION section; option B 'What was your breakthrough aha moment?' row 3459457 (new range) needs Zac's OK"
 },
 {
  "from": 164628,
  "to": 167649,
  "who": "guest",
  "text": "even after building successful businesses",
  "role": "before"
 },
 {
  "from": 168679,
  "to": 170990,
  "who": "guest",
  "text": "and helping thousands of people",
  "role": "before"
 },
 {
  "from": 171530,
  "to": 173891,
  "who": "guest",
  "text": "over the years, I realized I was still operating",
  "role": "before"
 },
 {
  "from": 174951,
  "to": 176672,
  "who": "guest",
  "text": "from like survival mode.",
  "role": "before"
 },
 {
  "from": 188710,
  "to": 193181,
  "who": "guest",
  "text": "in twenty twenty four my husband became very ill and eventually passed away.",
  "role": "moment"
 },
 {
  "from": 194581,
  "to": 198922,
  "who": "guest",
  "text": "And that period in my life forced me to really slow down",
  "role": "moment"
 },
 {
  "from": 218016,
  "to": 221537,
  "who": "guest",
  "text": "And I built this life that looked so great on paper.",
  "role": "moment"
 },
 {
  "from": 223037,
  "to": 226718,
  "who": "guest",
  "text": "but internally I realized that I'm absolutely exhausted",
  "role": "moment"
 },
 {
  "from": 232630,
  "to": 234359,
  "who": "guest",
  "text": "constantly operating from go mode.",
  "role": "moment"
 },
 {
  "from": 234720,
  "to": 236000,
  "who": "guest",
  "text": "And that was like a",
  "role": "moment"
 },
 {
  "from": 237341,
  "to": 239321,
  "who": "guest",
  "text": "real breakthrough for me",
  "role": "moment"
 },
 {
  "from": 251500,
  "to": 254500,
  "who": "guest",
  "text": "how do I actually wanna live my life right now.",
  "role": "after",
  "new_range": true,
  "note": "[est] inside row 247989, starts on 'how' after 'tragedy and and', ends 'now.'; word-read"
 },
 {
  "from": 260664,
  "to": 262034,
  "who": "guest",
  "text": "deciding to sell my home,",
  "role": "after"
 },
 {
  "from": 262755,
  "to": 264045,
  "who": "guest",
  "text": "simplifying my life,",
  "role": "after"
 },
 {
  "from": 265126,
  "to": 268627,
  "who": "guest",
  "text": "stepping into a fully nomadic lifestyle.",
  "role": "after"
 },
 {
  "from": 281938,
  "to": 285700,
  "who": "guest",
  "text": "I'm not a digital nomad, I am a digital slow mad.",
  "role": "after"
 },
 {
  "from": 305138,
  "to": 307660,
  "who": "guest",
  "text": "ironically once I stopped building",
  "role": "after"
 },
 {
  "from": 308921,
  "to": 311883,
  "who": "guest",
  "text": "from survival and started building",
  "role": "after"
 },
 {
  "from": 314185,
  "to": 315926,
  "who": "guest",
  "text": "from a different point of view",
  "role": "after"
 },
 {
  "from": 320891,
  "to": 324083,
  "who": "guest",
  "text": "that my businesses continue to flourish.",
  "role": "after"
 },
 {
  "from": 3491067,
  "to": 3497705,
  "who": "guest",
  "text": "you are allowed to redesign your life, your business, you're allowed to redesign your priorities at any time",
  "role": "payoff"
 }
]
```
Row edges from words.tsv except 251500-254500 (estimate, word file has no times for 240-258 s; word-read the new export, start on "how", end on "now."). Pause 193181-194581 (1.4 s) is cut between pieces. Time jumps get a zoom flip: 8154>164628, 176672>188710, 198922>218016, 239321>251500, 268627>281938, 285700>305138, 324083>3491067.

## Estimated length
67.2 s of speech (cold 5.3 + question 1.5 + body 53.8 + payoff 6.6), then the open loop card and the 3.6 s end card.
Without the new export: about 64.2 s. With option B question: about +1 s.

## Hook card
Kicker: SHERI'S BREAKTHROUGH (spelling still ASK ZAC: folder and YouTube say Sheri, Zac says Cherie/Shuri/Sheree on tape)
Lines: GREAT ON PAPER. / ABSOLUTELY EXHAUSTED. (5 words, from 219606-221537 and 225598-226718)

## Cards (her exact words, max 3, none on the payoff)
| # | Card | Anchor (source ms) |
|---|---|---|
| 1 | SURVIVAL MODE | "survival" 175752, 2.0 s (overlay across the 176672 join) |
| 2 | GO MODE | "go" 233850, 2.0 s (overlay across the 234359 join) |
| 3 | DIGITAL SLOW MAD | "slow" 284399, 2.0 s (ends before the 305138 join) |

## OPEN LOOP card
**HER $600 RENT / WITH AN OCEAN VIEW.** (7 words)
Source row: [46:15.6 | 2775601-2801162] "I put myself right now here in Vietnam ... My rent right now is six hundred dollars. I have two bedrooms, two bathrooms ... I have a beautiful ocean view right here." Context: [45:46.4 | 2746373-2775462] "my favorite word right now in the dictionary is geo arbitrage."
Honesty: her own rent, in her words. She does not say which dollars, so the card says only "$600", no currency code. Backup: "HER FAVOURITE WORD: GEO ARBITRAGE."

## Risks and guards
1. **Question take.** The default is the show-intro line ("their"), not a direct ask. Guard: tell Zac plainly (above); offer option B only with his OK; never splice. Frame-check Zac at 6623-8154 (intro, solo) before use.
2. **Loss and money framing.** Her husband's death is her story; "my businesses continue to flourish" and $600 rent are her experience, not a promise. Guard: no card on the death line or the flourish line, caption frames both as hers.
3. **Many short pieces (24).** Guard: min piece 1.28 s, alternate zoom flips; listen check 236000>237341 ("a / real") and 315926>320891 ("view / that"). If the "a / real" join jars, do not play 234720-239321 whole (it keeps the stumble); use "a real breakthrough for me" 237201-239321 alone, as in the old plan.

## Self rating
Draft 1: 7/10. No usable question in the plan (-1, now resolved and stated). Hook was the result (-1). Survival mode landed at about 18 s (-1).
Fixes: intro question as default with honest options; cold open and conflict hook; cut the 8 s opener and the goosebumps stumble; added her own turn line; payoff card removed.
**Final: 10/10** on the story (stakes at about 9 s after the question, clear moment, concrete after: sold her home, nomadic, businesses still flourishing; payoff lands; honest specific open loop). The question take itself is the best that exists, not a direct ask: flagged to Zac, not counted as a story point.
