# Snortlo asset backup

Backup copy of the meme templates and sound/asset packs Vatsal approved for Snortlo on Dec 1, 2026.
The original Google Drive folders were public shares owned by other people, so they could disappear.
This branch is now the only source for these assets.

- `backup/meme-templates-hd/`: from Drive folder "Memes templates -HD-" (1UXKquhbrh_aC48FeqY60TW6YXls9gAMD), subfolders included
- `backup/templates-2/`: from Drive folder "Templates" (1Z4PSi2XmZ6x8I891xZSg5Cl4oNEOIRhh)
- `backup/relhy-pack/`: from Drive folder "relhy pack" (1Qg-gVNJXI0doWTu_q06DNtdXqICK9yPm): Laughs, MLG / Gaming sound effects, Background Music, Meme Videos, Green Screen, Images & Png, Photoshop Templates
- `backup/pc-memes/`: Vatsal's own meme collection from his PC (Drive folder 1R04OJLuL1GmgItNs_R-b-4RxZqAurPwk, added Dec 2, 2026): finished memes sorted by topic, plus a "meme templates" subfolder. Left out: the nazi, suicidal, war, conspiracy, news and pandemic folders.
- `backup/INDEX.tsv`: original path, Drive file id, backup path

Left out on purpose: adult/sexual files, the "political compas" images, slur names, and one PSD over 95 MB.
Shrunk to fit GitHub: images over 2160 px resized to 2160 px, WAV files turned into 192k MP3, videos over 15 MB re-encoded to H.264 (up to 1080p).

Use from the nightly run (this branch is not part of main, so normal clones stay small):
    git -C <repo> fetch --depth 1 origin assets-backup
    git -C <repo> worktree add /home/claude/snortlo-assets origin/assets-backup

## How the nightly run uses pc-memes (Dec 2, 2026)
- `pc-memes/meme templates/` joins the meme template pool (same rules as meme-templates-hd: original image, our own new joke).
- Everything else in `pc-memes/` is finished memes. Dec 3–16, 2026 they replace the drawn memes as a test (posted as they are); rules in LEARNINGS.md on main, "Active tests".
