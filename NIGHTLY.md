# Nightly task schedule (UPDATED Oct 27, 2026; the live prompt is in the scheduled task "All channels nightly")

## SNORTLO IS PAUSED from Dec 26, 2026 (stopped by Vatsal; this overrides everything below, every other doc and the nightly prompt)
**Make nothing for Snortlo until Vatsal asks for it again**, even where a line says "daily", "always on" or "Snortlo only":
- No stories, memes (A, B, C), Lo Explains, Congress Moments, full cuts or Sunday compilations: don't write, voice, render, schedule or log any.
- No Snortlo experiments, picks or scores (`pick.py`, `log_post.py`), no sound or template collecting (relhy, TikTok megapack, MyInstants), no Snortlo rules of thumb, proposals or Sit-Down List items, and no Sunday "Snortlo week" findings. `metrics.py` may still run, for the brand channels' numbers only.
- **Everything else goes on as planned:** Keegix and Staffkin podcasts, Waypoint explainers, their Shorts, and the ONE-TIME blocks below. Where a step waits for the Snortlo scripts (voices, for example), start it right away without them.
- If nothing else is due tonight, stop early: no filler work.
- Delete nothing of Snortlo's: leave its files, engine code, channels and videos as they are, also in the 8-day clean-up, and leave anything already in Postiz alone. Don't replace it with another series or a new use of the channel.

## ONE-TIME: four podcast episodes on the Sat Dec 26, 2026 run (written Dec 25, 5:15 PM by a chat session)
All four scripts are finished. **Don't write or rewrite them** (change only `visuals`, if photo review needs it), no news segment to add. Make them in this order, soonest air date first:

| # | Script | Render to | Full episode (YouTube only, 10:00) |
|---|---|---|---|
| 1 | podcasts/keegix/keegix-ep09-automation.json | media/pod-keegix-ep09-automation.mp4 | Keegix, Tue Dec 29 |
| 2 | podcasts/staffkin/staffkin-ep09-communication.json | media/pod-staffkin-ep09-communication.mp4 | Staffkin, Thu Dec 31 (moved up from Monday's run so a bad night can't cost it) |
| 3 | podcasts/keegix/keegix-ep10-guest-reviews.json | see the January block below | Keegix, Tue Jan 5 |
| 4 | podcasts/staffkin/staffkin-ep10-interviews-feel-right.json | see the January block below | Staffkin, Thu Jan 7 |

1. **Voices:** all four plus the night's Snortlo scripts in ONE `voices` call (the four are 1,854 lines, about 65 min on Kaggle). Start it as soon as the Snortlo scripts exist.
2. **If the Kaggle queue stalls or the download is refused,** episodes 1 and 2 don't wait: render them the same night on Chatterbox, in order. Episodes 3 and 4 wait for the next night.
   Before falling back for 3 and 4, try last night's voices: Kaggle keeps every version, and the Dec 25 run voiced both. If tonight's push prints "pushed version N", try
   `python3 kaggle_tts.py recover <N-2> /tmp/snortlo-voice`, then N-1 and N-3. It needs no GPU. Then rerun `voices` (recovered lines count as cached).
3. **Push and schedule each episode as soon as it passes photo review and qc,** before rendering the next one, so a restart can't cost a finished one. Never schedule a broken one (rule 4 of the January block).
4. **Shorts** for 1 and 2: the usual one a day at 12:00 for five days after air (YouTube + Facebook, never Instagram; 15:00 if 12:00 is taken). Counted Dec 25: this stays inside the upload limits (4 a day through Dec 30, then 2).
**Dec 26 run:** episodes 1 and 2 made on Chatterbox and scheduled. Episodes 3 and 4 DEFERRED: Kaggle version 60 (all four scripts) ran after the 60-min queue cap but its download was refused (429) all night; it's in voice_state.json `unfetched_versions`, so the next `voices` recovers it first (or `python3 kaggle_tts.py recover 60 /tmp/snortlo-voice`).
5. Any still "to do" after tonight go first on the next run, any weekday, soonest air date first. This block expires after the Jan 4, 2027 run.

## ONE-TIME: two January podcast episodes (first run on or after Fri Dec 25, 2026)
Vatsal approved both scripts, their air dates and the January topics on Dec 24, 2026, and wants these two made on the Dec 25 run
("1 should be made tonight"), ahead of the usual 3-to-12-day window. If both rows in podcasts/TOPICS.md (January 2027) already say "made",
ignore this. It expires after the Jan 4, 2027 run.

**The scripts are written and approved. Don't rewrite or swap them** (change only `visuals`, if photo review needs it). No news segment.

| Script | Render to | Full episode (YouTube only) |
|---|---|---|
| podcasts/keegix/keegix-ep10-guest-reviews.json | media/pod-keegix-ep10-guest-reviews.mp4 | Keegix YouTube, Tue Jan 5, 10:00 |
| podcasts/staffkin/staffkin-ep10-interviews-feel-right.json | media/pod-staffkin-ep10-interviews-feel-right.mp4 | Staffkin YouTube, Thu Jan 7, 10:00 |

1. **Christmas specials come first** (block below), then everything else that posts in the next days. These two are rendered and scheduled last, Keegix first.
2. **Voices:** add both to the same `nightly.py voices` call as the Christmas scripts (about 7,600 words more).
   **Normal podcast fail-safe here:** if Kaggle is down, defer these two to the next night; the Christmas exception does not cover them.
3. If the night runs out of time, do as many as fit and make the rest on the next run, any weekday. Log which one was left and why. Push and schedule
   the Christmas episodes before starting these renders, so a restart can't cost them.
4. **Render, photo review, `block`, qc:** as usual. Never schedule a broken one (missing or garbled audio, blank frames, under 19 min, a photo with people or
   logos that a re-render didn't fix): mark its row "made, HELD: <why>" and carry on.
5. **Shorts** (YouTube + Facebook, never Instagram; usual captions). Approved brand posts already sit at 12:00 on Keegix Facebook Jan 6 and Staffkin Facebook Jan 9:
   - Keegix, shorts 1 to 5: Jan 6 at 15:00, then Jan 7, 8, 9 and 10 at 12:00.
   - Staffkin, shorts 1 to 5: Jan 8 at 12:00, Jan 9 at 15:00, then Jan 10, 11 and 12 at 12:00.
   Keegix + Staffkin YouTube stays at 2 a day combined. If a slot is taken, use the next free one and keep the order.
6. Keep the pod-* files in media/ until their last Short is published (Jan 12), past the 8-day clean-up.
7. Keegix ep 9 and Staffkin ep 9 are in the block above, made on the Dec 26 run.
8. Log it, set the two rows to "made <date>, scheduled", and leave this block for history.

**Dec 25 run:** both January episodes DEFERRED (Kaggle down: the night's Kaggle output couldn't be downloaded, 429 for 8+ h). Make both on the next run (Sat Dec 26), Keegix first, alongside Keegix ep 9.

## ONE-TIME: Christmas specials (first run on or after Fri Dec 25, 2026)
Vatsal approved the three scripts, the times and the upload exception below on Dec 24, 2026. If the
three rows marked "Christmas special" in podcasts/TOPICS.md and waypoint/TOPICS.md already say "made", ignore it. It
expires after the Dec 28, 2026 run: past that date, make nothing from it.

**The scripts are written and approved. Don't rewrite or swap them** (change only `visuals`, if photo review needs it):

| Script | Render to | Full episode (YouTube only) |
|---|---|---|
| podcasts/staffkin/staffkin-ep08b-switching-off.json | media/pod-staffkin-ep08b-switching-off.mp4 | Staffkin YouTube, Fri Dec 25, 15:00 |
| podcasts/keegix/keegix-ep07c-christmas-guests.json | media/pod-keegix-ep07c-christmas-guests.mp4 | Keegix YouTube, Fri Dec 25, 15:00 |
| waypoint/wp08b-boxing-day.json | media/wp-wp08b-boxing-day.mp4 | Waypoint YouTube, Sat Dec 26, 10:00 |

1. **Voices:** add all three to the same `nightly.py voices` call as the night's other scripts (about 10,000 words more).
   **Exception to the fail-safe for these three only:** if Kaggle is down, don't defer them to the next night. Render them the
   same night with the engine `voices` wrote to engine/.voice_engine (Chatterbox, same voice clips), in the table's order.
   Whatever isn't finished goes out on the next run.
2. **Render, photo review, `block`, qc:** as usual (PODCAST_FORMAT.md, waypoint/WAYPOINT_FORMAT.md). Render them before
   anything that posts later than they do.
   **Never schedule a broken one:** if an episode has missing or garbled audio, blank frames, the wrong length (podcasts at least
   19 min, Waypoint 10:00 to 15:30) or a photo with people or logos that a re-render didn't fix, leave it and its Shorts
   unscheduled, mark its row "made, HELD: <why>" and carry on with the others.
3. **Shorts** (one a day per brand, that brand's YouTube + Facebook, never Instagram; usual captions):
   - Waypoint, 12:00: Dec 26 = short 2 ("Most stores here can't open"), Dec 27 = short 1, Dec 28 = short 3.
   - Keegix, shorts 1 to 5: Dec 26, 27, 28 and 29 at 12:00, Dec 30 at 15:00.
   - Staffkin, shorts 1 to 5: Dec 26 to 30 at 17:00 (12:00 is taken by ep 8's Shorts on Dec 26 to 29).
4. **Upload exception:** Keegix + Staffkin YouTube may go up to 4 uploads a day combined, Dec 25 to Dec 30 only. From Dec 31
   it's back to 2. The one-post-per-channel-in-2-hours rule still holds.
5. Never move, edit or delete what's already in Postiz. If a slot above is taken or has passed, use the next free 10:00,
   12:00, 15:00 or 17:00 for that channel, and keep the order: full episode first, then its Shorts.
6. The regular rows (Keegix ep 9 for Dec 29, Staffkin ep 9 for Dec 31, the Waypoint list) carry on as normal.
7. Log it, set the three rows to "made <date>, scheduled", and leave this block for history.

**Dec 5, 2026: SLEEP STORIES STOPPED by Vatsal ("Stop the sleep stories effective immediately").** Never write, voice, render or schedule a sleep story again (including media/long-sleepy-stories-1-web.mp4), and don't bring them back as an experiment or proposal. Fridays use the freed YouTube slot like any other day (meme B, then meme C, if the cap allows). Older lines below that mention sleep stories are history only.

**Oct 27, 2026:**
- One nightly run now does every channel: Snortlo, sleep stories, and on Saturdays and Mondays the Keegix and Staffkin podcasts.
- Voices come from Qwen3 house voices on Kaggle at 1.10x, with a fail-safe (engine/voice_backend.py, engine/nightly.py).
- New Snortlo series "Lo Explains" posts Mon, Wed and Fri in meme B's slot (CONCEPTS.md).

**Nov 11, 2026: Google approved the quota increase. An upload now costs 1 unit instead of 1,600, and the shared project allows 100 uploads a day, so the Snortlo YouTube cap is back to 5** (it was 4 from Oct 26). Google granted the quota only for the use case in the application (our own original videos on our own channels via Postiz), so stay within that.

Owner approved on Oct 15, 2026 (after the first-week analytics review):
- 1–2 part stories where every part stands on its own
- meme B on YouTube in place of Part 3
- the recurring meme series "Lo vs Life"
- YouTube long form paused, except sleep stories
- the Part 2 hand-off fix
- Instagram cut to 3 reels a day, with share stickers

Earlier schedule: Oct 8.

## Stories (PAUSED Dec 26, 2026, see the top; before that always on): 1 or 2 parts, never 3
- **Nov 15, 2026 (Vatsal approved):** stories post at 9 AM or noon only; the 5 PM slot is dropped (5 PM 5.56, n=15 vs 9 AM 5.84, n=20 and noon 5.77, n=15).
- pick.py's `parts` setting (1 or 2) is an experiment.
- Part 1 (or the single part) posts at the picked `part1_hour`. In 2-part stories, Part 2 posts **30 minutes before** Part 1, so Part 1's "PART 2 IS UP" sticker is true and the two sit side by side on the profile.
- On 1-part days Instagram gets the story plus memes A and B.

## Memes: "Lo vs Life" (PAUSED Dec 26, 2026, see the top)
- **Meme C (Vatsal approved Nov 15, 2026):** a third Lo vs Life meme fills the 5th Snortlo YouTube slot. YouTube ONLY (no Facebook, no Instagram), always at **20:00**. Make it only when a YouTube slot is still free after everything else in the fill order (usually Tue, Thu, Sat, Sun; Mon/Wed/Fri only if Congress or meme B didn't use a slot). Run `python3 engine/pick.py meme` a third time and follow it except `post_hour` (always 20); never repeat a joke from A or B. Series number continues (A, B, C in order), same share sticker and caption rules. Log it with `log_post.py meme <slug> C ...` with "post_hour": 20. If meme A or B would land within 1 h of 20:00, move that one, not meme C.
Every meme is an episode of Lo vs Life. See STORY_FORMAT.md for the series tag, the snort sound logo and the #LoVsLife hashtag.
- Every story still gets a full cut (`media/<slug>-full.mp4`). It's used for the Wednesday Facebook post and the Sunday Facebook compilation.

## Daily posting grid (America/Halifax) (all Snortlo: PAUSED Dec 26, 2026, see the top)
| Post | YouTube | Facebook | Instagram |
|---|---|---|---|
| Story Part 2 (part1_hour − 30 min) | yes | yes | yes |
| Story Part 1 (part1_hour) | yes | yes | yes |
| Meme A (its post_hour) | yes | yes | yes |
| Meme B (its post_hour, moved 2 h if it clashes with A or the story) | **yes (new)**, except Mon/Wed/Fri when Lo Explains takes this slot | yes | no |
| Lo Explains (Mon/Wed/Fri, at meme B's hour) | yes | yes | only on 1-part days |
| Congress Moment, 13:00 (if gov/ENABLED) | when it fits the 5-upload cap (always on non-Fridays) | daily | **no** |
| ~~Sleep stories~~ STOPPED by Vatsal Dec 5, 2026 (never post) | no | no | no |
| Meme C (20:00, only when a 5th YouTube slot is free; since Nov 15, 2026) | yes | no | no |
| Story full cut, Wednesdays (2 h after Part 1) | **no (paused)** | yes | no |
| Weekly compilation, Sundays 12:00 | **no (paused)** | yes | no |

- **YouTube:** at most **5** uploads a day (since Nov 11, 2026). Fill in this order: the story parts (1 or 2), meme A, the 3rd item (Lo Explains on Mon/Wed/Fri, otherwise meme B), Congress, then meme B on Lo Explains days, then meme C (since Nov 15, 2026) in any slot still free. Fridays are like any other day since sleep stories were stopped (Dec 5, 2026). Count before scheduling and never go over 5.
- **Instagram:** 3 reels a day: Part 2, Part 1 and meme A, or on 1-part days the story plus memes A and B. Reach stalled after Oct 11 while we were posting 6 a day.
- **Share stickers:** every meme and every Part 2 ends with a "SEND THIS TO YOUR …" sticker (`end_card`, see STORY_FORMAT.md). Part 1 ends with "PART 2 IS UP / ON THE PROFILE".
- **Experiments:** log both memes (A and B) with log_post.py now that both go to YouTube.
- **Housekeeping:** delete media older than 8 days, so Sunday's compilation still has the week's full cuts.

## Review
Look at the YouTube stayed-to-watch rate, Instagram reach, and subscriber and follower growth after about 10 days (around Oct 26). If YouTube long form is wanted back, re-enable it then.
