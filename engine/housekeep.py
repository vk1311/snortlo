#!/usr/bin/env python3
"""List media files the nightly housekeeping may delete (Dec 13, 2026).

Usage: python3 engine/housekeep.py [days=8]
Prints `git rm` candidates: media/ files first added more than <days> days ago (git add date),
skipping the permanent keeps (lunch-thief, the two sample memes, gov-time-expired,
long-sleepy-stories-1). pod-*/wp-* sets are printed separately: delete a set only when
schedule-log.md shows all its posts (episode + every Short) are already published.
Deletes nothing itself.
"""
import datetime, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KEEP = re.compile(r"lunch-thief|meme-3am-snack|meme-you-too|gov-time-expired|long-sleepy-stories-1[-.]")
days = int(sys.argv[1]) if len(sys.argv) > 1 else 8
cutoff = (datetime.date.today() - datetime.timedelta(days=days)).isoformat()
log = subprocess.run(["git", "-C", ROOT, "log", "--diff-filter=A", "--name-only", "--format=@%ad",
                      "--date=short", "--", "media/"], capture_output=True, text=True).stdout
added, date = {}, None
for line in log.splitlines():
    if line.startswith("@"):
        date = line[1:]
    elif line.strip():
        added[line.strip()] = date  # log is newest first, so the last seen date is the first add
present = set("media/" + f for f in os.listdir(os.path.join(ROOT, "media")))
old = sorted(f for f in present if f in added and added[f] < cutoff and not KEEP.search(f))
plain = [f for f in old if not re.match(r"media/(pod|wp)-", f)]
sets = sorted({re.sub(r"(-short\d|-thumb)$", "", f.split("/")[1].split(".")[0]) for f in old if f not in plain})
print("# older than", cutoff, "- safe to git rm:")
for f in plain:
    print(added[f], f)
print("# pod/wp sets: delete only if every post is published (check schedule-log.md):")
for s in sets:
    print(s)
