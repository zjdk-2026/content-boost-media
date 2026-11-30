# BMP breakthrough reel: Riverside source prep (per guest)

Goal per guest folder /home/claude/<g>/: plan.json + words.json ready for `python3 kit/build.py <g>`, and a COMPLETED 1080p Riverside export of a source edit.

1. plan.json (format: copy /home/claude/jim/plan.json). Fields: guest, edit, pieces [{from,to,who:guest|zac,text,role:cold|question|body|payoff}] in ORIGINAL edit playable ms (from plan_review.md's improved JSON cut list; for Martin use OPTION A), hook {kicker, line}, label {name, role}, cards [{v (source ms of the spoken word), big, small?, dur_s}] (reviewer's cards; where the reviewer says a card is a timeline overlay, still give v = word ms), notes, name (file name without .mp4), final {}.
   keep blocks: rs = sorted((max(10,from-2500), to+2500)); merge when next start - prev end < 15000.
2. words.json: Riverside editing_read_aligned_transcript(editId, detail "words", startMs, endMs) over every keep block (windows of about 120 s; large results are saved to a file, parse it). Save list of {speaker,text,startMs,endMs} (playable ms, both speakers, sorted, dedup). Check every piece from/to equals a word start/end (fix to nearest word edge and note it).
3. Riverside source edit: editing_clone_edit of the edit (MANUAL), title "BMP <G> BM01 source". Cut away everything outside the keep blocks with editing_cut_time_ranges (start >= 10 ms; end inside duration; cut from the END backwards so earlier times do not shift). Then editing_batch: delete the hooks media clip / logo / speaker overlays if present, set captions visibility off, apply Grid layout ooo-grid-fill-2-tiles-landscape on every scene with LEFT tile = guest track, RIGHT tile = Zac track (match tracks by name), Magic Audio on every track (editing_set_magic_audio). Read guide with editing_get_editing_guide first if unsure.
   Record in plan.json: source_edit_clone, export_title, source_duration (clone duration), blocks [[keep_start_ms, export_offset_ms],...] and blen [len,...] (block i starts at sum of previous blen in the export).
   Verify the clone's playable duration == sum(blen) (within 50 ms) and read 2 words at the start of block 2 in the clone to confirm the offset mapping.
4. exports_create_export 1080p (max 4 at a time in parallel), poll exports_get_export until COMPLETED; record export_id, export_status.
Never edit the original edit. Do not download anything.
