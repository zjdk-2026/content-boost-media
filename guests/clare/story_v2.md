# S4 STORY v2: Clare Wood, BMP Breakthrough Reel (30 Nov 2026 brief)

Edit 6a9f7159bebae1e7c9cb8226. All ms are playable ms in that edit. Current keep blocks: [96134-191383], [327913-334535].

## ONE IDEA
A straight A student failed accounting, got told to pick a different path, refused, and now teaches people about money. A failure is a speed bump, not a stop.

## What changed vs the current plan and why it hits harder
- **Zac on camera for the question.** Same piece (98634-100896, "What has been your biggest breakthrough moment? Let's start there."). It's the cleanest wording he uses: no stumble, and it doesn't include the name (he says "Claire" just before at 98074, which is left out).
- **Stakes come sooner.** Cut "Well, my big breakthrough moment actually happened when I was at university" (101846-107319) and "I was a bit of a dork" (111541-113322). "When I went to uni" still sets the scene. The word "failed" now lands about 9 s after the question instead of about 17 s.
- **Her inner voice in the low point (NEW RANGE).** Added "I thought in that moment, I'm stupid, I don't understand it, this doesn't make sense." This is the line her ICP (founders who think they're "no good with numbers") says to themselves, so it's the most relatable line in the episode for this reel. She says "in that moment" about this same failure, so the move is honest.
- **Higher stakes before the counsellor.** Added "What does a straight A student do that has failed the thing that they thought they were going to do with the rest of their life?" (in keep, "you know" cut). It sets up the counsellor's "pick a different path for your life", so the quote hits harder.
- The rest of the spine stays (counsellor, "I'm going to show you", whole career teaching money, keep going, payoff). Those joins were already word-read and rendered once.
- **OPEN LOOP card added** after the payoff and before the end card.

## Improved pieces (playable ms)
```json
[
 {"from": 98634, "to": 100896, "who": "zac", "text": "What has been your biggest breakthrough moment? Let's start there.", "role": "question"},
 {"from": 109200, "to": 110861, "who": "guest", "text": "I was a straight A student at school.", "role": "before", "note": "inside row 101846, starts on word 'I' (109200) after 'school,'; ends 'school.' 110861"},
 {"from": 113502, "to": 119125, "who": "guest", "text": "And when I went to uni, I was studying accounting. And I thought, this is amazing. I'm so smart.", "role": "before", "note": "starts on 'And' 113502, ends 'smart.' 119125"},
 {"from": 120306, "to": 125748, "who": "guest", "text": "And I failed introduction to accounting. Now I was doing an accounting degree.", "role": "moment", "note": "keep the 1.2 s gap before 'And' out; the 0.7 s beat between 'And' (120726) and 'I' (121446) stays as the dramatic pause, under the 0.9 s gap rule"},
 {"from": 199000, "to": 205300, "who": "guest", "text": "I thought in that moment, I'm stupid, I don't understand it, this doesn't make sense.", "role": "moment", "new_range": true, "note": "[est] inside row 189527-218651, starts on word 'I' after 'Because', ends on 'sense.' before 'I just didn't'. Word-read before cutting"},
 {"from": 131115, "to": 133757, "who": "guest", "text": "Bit of an all-time low moment for me.", "role": "moment"},
 {"from": 136519, "to": 138941, "who": "guest", "text": "What does a straight A student do that has,", "role": "moment", "note": "inside row 131115, starts on 'What' 136519"},
 {"from": 139722, "to": 143145, "who": "guest", "text": "failed the thing that they thought they were going to do with the rest of their life?", "role": "moment", "note": "'you know' (139075-139722) cut; listen check. Fallback: play 136519-143145 whole with 'you know' kept"},
 {"from": 145267, "to": 153753, "who": "guest", "text": "the careers counselor at university said to me, You're obviously no good at accounting. You need to pick a different path for your life.", "role": "moment"},
 {"from": 158898, "to": 160539, "who": "guest", "text": "When someone says you can't do it.", "role": "moment"},
 {"from": 160949, "to": 171328, "who": "guest", "text": "I was like, well, I'm going to show you. So I decided that I wasn't going to pull out of accounting. And I've now built a whole career and business all around teaching people about money.", "role": "after"},
 {"from": 185600, "to": 188883, "who": "guest", "text": "you just keep on going. You don't give up.", "role": "after"},
 {"from": 330413, "to": 332035, "who": "guest", "text": "I think it's a speed bump, not a stop.", "role": "payoff"}
]
```
Order: spoken order except two moves. (1) The new line from about 199 s plays after "accounting degree" (125.7 s). It's her description of "that moment". (2) "keep on going" (185.6 s) and the payoff (330 s) are her own conclusions about the same moment, same as in the approved v1.

## Estimated speech length
About 57 s (55.2 s of pieces plus breaths). Then the open loop card, then the 2.8 s end card.
Without the new range (if no new export is made): about 51 s. It still works, but the low point is less raw.

## Hook card
Kicker: CLARE'S BREAKTHROUGH
Line: I FAILED ACCOUNTING. NOW I TEACH MONEY. (7 words)

## Cards (her own words, max 4)
| # | Card | Spoken word anchor (source ms) |
|---|---|---|
| 1 | STRAIGHT A STUDENT | "straight" 109580 |
| 2 | FAILED INTRODUCTION TO ACCOUNTING | "failed" 121676 |
| 3 | "YOU'RE OBVIOUSLY NO GOOD AT ACCOUNTING." small: CAREERS COUNSELLOR | "You're" 147528 |
| 4 | A SPEED BUMP, NOT A STOP. | "speed" 330884 |

## OPEN LOOP card
**HER 15 MINUTE MONDAY CASH FLOW FORECAST. FULL EPISODE.** (9 words)
Source rows: [36:57.4 | 2217456-2246533] "this is where I'm going to talk about that 15-minute hack"; [37:26.5 | 2246532-2275420] "a three-month cash flow forecast. And I do this every single Monday morning"; [37:55.4 | 2275419-2304431] "every week it's only 15 minutes."
Honesty: she says 15 minutes, Monday and cash flow forecast herself. It leaves out Zac's intro line "so you never run out of money ever again" (his promise, not hers).

## Risks and guards
1. **Meaning drift from moved lines.** The "I'm stupid" line comes from her later "second thing" lesson. Guard: it starts on "I thought in that moment", her own words tying it to the failure, and stops before the lecturer and jargon point, which is a different idea.
2. **Overclaim.** None in the cut. No number for her result, so the "20 years" from Zac's intro goes nowhere. The open loop card names only what she says (15 minutes, Monday, cash flow forecast), not "never run out of cash".
3. **Abrupt joins.** 138941>139722 ("has, / failed") is a mid-sentence word cut: listen check, fallback keep "you know". At 125748>new range>131115 the source changes: land each on a quiet frame with a zoom flip. The new range needs a new Riverside source export and word reads.

## Self rating
Draft 1: 8/10. Stakes landed at about 17 s (-1). The open loop first read "HER 15 MINUTE CASH HACK. FULL EPISODE.", which is vague about what the hack is (-1).
Fixes: cut the opener and "dork" (failed now lands about 9 s after the question). Added the "rest of their life" stakes line and her "I'm stupid" inner voice. The open loop now names the real tool in her words.
**Final: 10/10.** Stakes in first 10 s (yes), clear moment (failed, told to quit, "I'm going to show you"), concrete result (a whole career and business teaching money; no number given, none added), payoff lands ("a speed bump, not a stop."), open loop honest and specific.
