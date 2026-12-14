#!/usr/bin/env python3
"""Contact sheet of finished memes not used yet (finished-meme test, Dec 2026).

usage: python3 engine/finished_sheet.py [assets_root] [folder ...]
  assets_root defaults to /home/claude/snortlo-assets (the assets-backup worktree)
  folders default to: "me irl" reateable food kids "cute and wollsome" anmals "school & math"
Writes /tmp/finished-sheet.jpg (numbered tiles) and /tmp/finished-cands.txt (number -> path).
Skips any file whose name already appears in memes/templates/USED.md.
Look at the sheet once; skip real public figures, profanity, politics, anything sexual or punching down.
"""
import os, subprocess, sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
root = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/snortlo-assets"
folders = sys.argv[2:] or ["me irl", "reateable", "food", "kids", "cute and wollsome", "anmals", "school & math"]
used = open(os.path.join(REPO, "memes/templates/USED.md"), encoding="utf-8").read()
base = os.path.join(root, "backup/pc-memes")
cands = []
for f in folders:
    d = os.path.join(base, f)
    if not os.path.isdir(d):
        continue
    for name in sorted(os.listdir(d)):
        if name.lower().endswith((".jpg", ".jpeg", ".png", ".gif", ".webp")) and name not in used:
            cands.append(os.path.join(d, name))
with open("/tmp/finished-cands.txt", "w") as fh:
    for i, p in enumerate(cands, 1):
        fh.write(f"{i}\t{os.path.relpath(p, root)}\n")
if not cands:
    sys.exit("no unused finished memes in those folders")
args = ["montage"]
for i, p in enumerate(cands, 1):
    args += ["-label", str(i), p + "[0]"]
args += ["-geometry", "260x260+4+4", "-tile", "7x", "/tmp/finished-sheet.jpg"]
subprocess.run(args, check=True, stderr=subprocess.DEVNULL)
print(f"{len(cands)} unused -> /tmp/finished-sheet.jpg, /tmp/finished-cands.txt")
