#!/usr/bin/env bash
# Dec 4, 2026: run `nightly.py voices` detached, and if it dies while Kaggle is still working
# (it was killed mid-run on Nov 20 and Dec 4), re-attach with `kaggle_tts.py collect` and rerun voices
# (which then finds every line cached). Usage (from engine/):
#   setsid nohup bash voices_bg.sh <json> ... > /tmp/voices.log 2>&1 < /dev/null & disown
# Poll /tmp/voices.log for the final JSON decision ("VOICES_BG DONE" marks the end).
cd "$(dirname "$0")"
[ -f ~/.kaggle/env.sh ] && source ~/.kaggle/env.sh
for attempt in 1 2; do
  if python3 nightly.py voices "$@"; then echo "VOICES_BG DONE"; exit 0; fi
  echo "VOICES_BG: voices exited non-zero (attempt $attempt); collecting from the running kernel"
  python3 kaggle_tts.py collect - /tmp/snortlo-voice || true
done
echo "VOICES_BG DONE (with errors)"; exit 1
