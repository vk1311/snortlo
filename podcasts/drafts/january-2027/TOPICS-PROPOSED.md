# January 2027 podcast topics: proposed

DRAFT for the owner to approve. Nothing here is scheduled and no audio has been made. `podcasts/TOPICS.md` is unchanged. These drafts sit outside `podcasts/keegix/` and `podcasts/staffkin/` so the nightly job doesn't pick them up.

None of these repeat a topic or backup already listed in `podcasts/TOPICS.md` or `waypoint/TOPICS.md`. Only the first episode of each show has been researched and scripted. For the rest, the opening hook is a made-up situation unless a source is linked, and every fact still needs a source before scripting.

## Keegix Podcast (Tuesdays 10:00 Halifax)

| Air date | Topic | Opening hook | Status |
|---|---|---|---|
| Jan 5 | How to get more good guest reviews, and reply to a bad one | "On most report cards, four out of five is a good mark. On a short-term rental page, it can look like something went wrong." | Full script: `keegix-ep10-guest-reviews.json` |
| Jan 12 | Pet-friendly hosting: rules, fees, cleaning and the neighbours' cat | "The booking said one small dog. The car door opened, and out came three, and one of them was a pony with good manners." | Topic only |
| Jan 19 | Co-hosting: how to split the work, the money and the 2 AM calls | "Two friends buy a cottage. A year later the cottage is doing great, and they're not speaking. It started with a laundry basket." | Topic only |
| Jan 26 | Noise, parties and neighbours: how to keep the street on your side | "The first complaint about your guests won't come from an app. It'll come from the woman next door, in a dressing gown, holding a flashlight." | Topic only |

**Backups**

| Topic | Opening hook |
|---|---|
| Accessible stays: small changes that let more people come | "One step at the front door. To most guests it's nothing. To one family, it's the reason they kept driving." |
| Superhost and guest favourite badges: what they mean and what they don't | "There's a small gold badge that some hosts lose sleep over. So let's ask the awkward question: does the guest even know what it means?" |
| The guest who comes back: how small places earn repeat visits | "The easiest guest to look after is the one who already knows which stair creaks." |

## Staffkin Podcast (Thursdays 10:00 Halifax)

| Air date | Topic | Opening hook | Status |
|---|---|---|---|
| Jan 7 | Why job interviews feel right and get it wrong (the halo effect) | "Researchers once ran friendly, get to know you interviews where the person answering was secretly giving random answers. The interviewers came away feeling they'd learned something useful." | Full script: `staffkin-ep10-interviews-feel-right.json` |
| Jan 14 | Is Blue Monday real? January at work, and what helps (airs the week before Monday, January 18) | "The saddest day of the year has a birthday. It showed up in a travel company's press release." ([source](https://en.wikipedia.org/wiki/Blue_Monday_(date))) | Topic only. Kind, no diagnosing, 9-8-8 mentioned |
| Jan 21 | Feedback that lands, and why some of it backfires | "A big review of feedback research found it helps on average. It also found that more than a third of the time, performance went down." ([source](https://cris.huji.ac.il/en/publications/the-effects-of-feedback-interventions-on-performance-a-historical/)) | Topic only |
| Jan 28 | New manager, old friends: the first 90 days of leading people you used to sit with | "On Friday you complained about the boss together. On Monday you are the boss, and the chat goes quiet when you walk in." | Topic only |

**Backups**

| Topic | Opening hook |
|---|---|
| Difficult conversations: how to start the one you're avoiding | "You've had the whole conversation already. In the shower, in the car, at three in the morning. The only person who hasn't heard it is them." |
| Performance reviews: why people dread them, on both sides of the table | "Two people sit down for a review. Both slept badly. Only one of them is allowed to say so." |
| Meetings: why there are so many, and which ones to keep | "Somebody booked a meeting to plan the meeting. Everyone laughed. Then everyone accepted." |

## Notes on the two scripts

- Both follow `PODCAST_FORMAT.md`. The optional news segment is left out, because news from December would be stale by the air dates. Add one when you make the episode.
- Rules were checked in December 2026 and are worded "as of December 2026". The three Airbnb help pages were read again live on December 24, 2026 and all match the script.
- Episode number 10 assumes the two December 29 and December 31 episodes stay as number 9.
- Two sources were read through summaries: the interviewer timing study (British Psychological Society article and the study's own abstract) and the hiring for similarity study (Kellogg article). Each is linked in the script.

## When each script has to be on `main` (added December 24, 2026)

The nightly job writes its own episode unless it's told the script is ready, so each approved script needs its file in `podcasts/<brand>/`, its row in `podcasts/TOPICS.md`, and a note at the top of `NIGHTLY.md` saying the script is approved and must not be rewritten.

| Episode | Nightly run that makes it | On `main` by |
|---|---|---|
| Keegix, Jan 5 | Saturday, January 2, 12:55 AM | Friday, January 1, evening |
| Staffkin, Jan 7 | Monday, January 4, 12:55 AM | Sunday, January 3, evening |

- Waypoint needs no January topics. Its approved list runs to number 20 on January 29.
- Proposed new dates for approved topics whose day passed without an episode: Keegix 8 (registries across Canada) on February 2, and Waypoint 9, 10 and 11 on February 1, 5 and 8.

## Fixed on December 24, 2026

- Keegix: the hotel reply study is now described the way its own summary does, and the card for the ratings study shows the years of its data.
- Staffkin: "people said" is now "more than half the people asked said", the line on asking everyone the same questions has its own source, and a loose line about timing is gone.
