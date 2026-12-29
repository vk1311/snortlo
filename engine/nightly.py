"""One command per step for the combined nightly run (all channels), so the scheduled task makes few tool calls.

    cd engine
    python3 nightly.py voices <script.json> ...      # ONE Kaggle run for every line tonight + fail-safe decision
    python3 nightly.py render <script.json>=<out.mp4> ...   # render everything (shorts, memes, sleep, podcasts)
    python3 nightly.py qc <out.mp4> ...              # durations, sizes and one contact sheet (qc.png) to glance at
    python3 nightly.py photos <pod-x.timeline.json>  # numbered sheet of every photo an episode used (photos.png)
    python3 nightly.py block <pod-x.timeline.json> 3 17 ...   # never use those photos again (then re-render)

Script types are detected from the JSON: Snortlo story/meme parts ("beats"), sleep stories ("stories"),
podcast episodes ("segments"). Podcast Shorts are cut automatically after the episode renders.

Fail-safe (owner's rule, Oct 27, 2026): Kaggle (Qwen3 house voices) down once -> podcasts are DEFERRED to the next
night and Snortlo retries Kaggle once after 15 minutes; Kaggle down twice in a row -> everything uses Chatterbox on
this machine (same voice clips), then Kokoro as the last resort. `voices` prints a JSON decision and writes
VOICE_ENGINE for `render` into .voice_engine.
"""
import json, os, re, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import voice_backend as VB

ENGINE_FILE = os.path.join(HERE, ".voice_engine")


def kind(d):
    if "segments" in d: return "podcast"
    if "stories" in d: return "sleep"
    return "short"


def lines_for(path):
    """Exactly the (voice, text) pairs each renderer will ask for, so tonight's Kaggle run covers them all."""
    d = json.load(open(path)); k = kind(d); out = []
    if k == "short":
        v0 = d.get("voice", "af_heart")
        out = [(b.get("voice", v0), b["text"]) for b in d["beats"] if b.get("text", "").strip()]
    elif k == "podcast":
        import podcast as P
        from podcast_brands import BRANDS
        B = BRANDS[d["brand"]]
        host = B["host"]
        guest = host if B.get("solo") else ({**d["guest"], "voice": B["guest_voice"]} if B.get("guest_voice") else d["guest"])
        for seg in d["segments"]:   # Waypoint explainers (brand "waypoint", solo): every line is the narrator's
            for ln in seg["lines"]:
                for s in P.sentences(ln["text"]):
                    out.append(((host if ln["who"] == "host" or B.get("solo") else guest)["voice"], s))
    else:
        import longform as L
        v = d.get("voice", "af_heart")
        def paras(txt):
            for para in L.paragraphs(txt):
                for _, s in L.sentences(para): out.append((v, s))
        if d.get("intro"): paras(d["intro"])
        for i, st in enumerate(d["stories"], 1):
            if d.get("announce", True):
                title = L.display_title(L.clean(st["title"]))
                out += [(v, f"Story {L.numword(i)}."), (v, title.rstrip(".") + ".")]
            paras(st["text"])
        if d.get("outro"): paras(d["outro"])
    return k, out


def recover_unfetched():
    """Voices Kaggle finished on an earlier night but wouldn't let us download (429): fetch them now, before any new run."""
    st = VB._state(); left = []
    for v in st.get("unfetched_versions", [])[-3:]:
        r = subprocess.run([sys.executable, os.path.join(HERE, "kaggle_tts.py"), "recover", str(v), VB.CACHE], capture_output=True, text=True)
        VB.log("recover version", v, "->", (r.stdout + r.stderr).strip()[-160:])
        if r.returncode != 0 and "429" in r.stdout + r.stderr or "rate limit" in (r.stdout + r.stderr).lower(): left.append(v)
    if st.get("unfetched_versions", []) != left:
        st["unfetched_versions"] = left; json.dump(st, open(VB.STATE, "w"), indent=1)


def remember_unfetched(msg):
    # Dec 26, 2026: a kernel we gave up on while QUEUED still runs later (v60 started ~20 min after the 60-min cap),
    # so remember it too; the next `voices` (or `kaggle_tts.py recover <v>` the same night) gets its voices.
    m = re.search(r"version (\d+) is finished", msg) or re.search(r"/(\d+) has status \"KernelWorkerStatus\.QUEUED", msg)
    if m:
        st = VB._state(); st["unfetched_versions"] = sorted({*st.get("unfetched_versions", []), int(m.group(1))})
        json.dump(st, open(VB.STATE, "w"), indent=1)


def cmd_voices(paths):
    recover_unfetched()
    kinds, lines = {}, []
    for p in paths:
        k, ls = lines_for(p); kinds[p] = k; lines += ls
    t0 = time.time()
    ok, msg, fails = VB.prefetch(lines)
    decision = {"kaggle_ok": ok, "kaggle_message": msg, "consecutive_kaggle_failures": fails, "lines": len(lines)}
    if not ok: remember_unfetched(msg)
    if ok:
        engine, defer = "auto", []
    elif fails >= 2:
        engine, defer = "chatterbox", []          # second failure in a row: fall back for everything
    else:
        # first failure: podcasts wait for tomorrow night; Snortlo tries Kaggle once more, then falls back tonight
        defer = [p for p, k in kinds.items() if k == "podcast"]
        snort = [l for p in paths if p not in defer for l in lines_for(p)[1]]
        engine = "chatterbox"
        if snort:
            VB.log("Kaggle failed once; retrying for Snortlo in 15 minutes")
            time.sleep(900)
            ok2, msg2, _ = VB.prefetch(snort)
            decision["snortlo_retry"] = msg2
            if ok2: engine = "auto"
    decision.update({"voice_engine": engine, "deferred_podcasts": defer, "seconds": round(time.time() - t0)})
    open(ENGINE_FILE, "w").write(engine)
    print(json.dumps(decision, indent=1))


def layout_warnings(d):
    """Cheap pre-render checks for mistakes QC keeps catching (Nov 2 and Nov 5: a character standing over the living-room TV)."""
    warn = []
    for i, b in enumerate(d.get("beats", [])):
        if b.get("set") == "living":
            for c in b.get("cast", []):
                if c.get("x", 0) >= 600 or c.get("to", 0) >= 600:
                    warn.append(f"beat {i}: {c.get('who')} at x={c.get('x')} stands over the living-room TV (keep x < 600)")
        if b.get("cards") and (b.get("cam") or {}).get("zoom", 1) > 1.1:
            warn.append(f"beat {i}: cards with a cam zoom get cropped")
        st = b.get("state") or {}
        busy = [k for k in ("whiteboard", "board", "sign") if st.get(k)]
        if b.get("cards") and busy:  # Nov 11: cards covered "BUILD THE BASKET" and "SHOW AND TELL"
            warn.append(f"beat {i}: cards pop in over the {busy[0]} text; blank it on this beat")
        bub = b.get("bubble") or {}
        if bub and b.get("set") == "office" and st.get("whiteboard") and bub.get("x", 0) < 700 and bub.get("y", 9999) < 700:
            # Nov 13: a speech bubble at (320, 520) sat on top of the "AISLE 7|SCREWS" whiteboard
            warn.append(f"beat {i}: speech bubble covers the whiteboard text; blank the whiteboard on this beat")
        if b.get("set") == "office" and st.get("cooler", True) is not False:
            for c in b.get("cast", []):
                if 800 <= max(c.get("x", 0), c.get("to", 0)) <= 960:  # Nov 13: a character overlapped the water cooler
                    warn.append(f"beat {i}: {c.get('who')} at x={c.get('x')} overlaps the water cooler (set cooler false or move)")
        long_cards = [t for t in b.get("cards", []) if len(str(t)) > 5]
        if long_cards:  # Nov 10: "COFFEE" + "SNACKS" overlapped side by side
            warn.append(f"beat {i}: cards longer than 5 characters overlap their neighbours: {long_cards}")
    return warn


# Photo searches that kept pulling people, foreign text, logos or off-topic frames (photo reviews Nov 7-21, 2026).
RISKY_SEARCHES = {"empty stool", "squash racket", "cafe counter", "stage curtain", "ring binder", "hotel desk", "apron hook", "lecture room", "spotlight stage", "hiking boots", "index cards", "unread mail", "washing line", "exam desk", "report card", "mirror hallway", "steep stairs", "checklist page", "restaurant table", "five stars", "bread board", "phone table", "laptop night", "old guidebook", "thank you note", "vintage car", "road atlas", "road map", "thank you note", "vintage car", "road atlas", "road map", "five stars", "bread board", "phone table", "laptop night", "old guidebook", "grand piano", "brass gears", "vinyl record", "sparkler", "music box", "blank envelope", "paper tray", "chalk sticks", "lined paper", "library stairs", "mantel clock", "old key", "coin toss", "blank notepad", "chalkboard menu", "kettle steam", "piano keys", "sheet music", "mercury drops", "desk window", "night window", "pressure gauge", "desk bell", "ferry dock", "clothespins", "front door", "bread oven", "cobblestone street", "laundry line", "snowy street", "green computer", "whiteboard marker", "cork board", "morning harbour", "fireworks", "evening window", "cinnamon buns", "jet engine", "airplane wing", "water faucet", "snowy rooftops", "rusty sign", "wine glass", "old book", "gift card", "stone archway", "large pie", "olive trees", "snowy mailbox", "copper pipes", "evergreen garland", "champagne glass", "abbey gate", "frozen lake", "wrapped present", "spiral notebook", "snowy trail", "red car vintage", "arctic ice", "garage tools", "iron anvil", "stack of books", "steel mill", "potted herbs", "hardware store", "brick building", "sticky notes", "rolled map", "gear wheels", "office tower at night", "glass facade", "factory machinery", "glass skyscraper", "world globe", "flags on poles", "calm sea", "desk lamp", "snowy parking", "ocean horizon", "montreal skyline", "thermometer", "empty break room", "rain window", "snowy road", "scrub brush", "linen stack", "white bedsheet", "bathtub", "folded blanket", "towel rack", "pillows", "cleaning caddy", "laundry room", "oven door", "sofa cushions", "folded sheets", "oil filled radiator", "spare batteries", "oil lamp", "bunk beds", "space heater", "stove pipe", "flashlight", "lantern", "starry night", "cabin interior", "water valve", "clipboard", "for lease", "storefront window", "main street", "file folders", "accordion", "keyboard", "paper stack", "potted fern", "clipboard pen", "desk plant", "survey clipboard", "headset", "wifi router", "empty office", "keyhole", "wall calendar", "maple tree", "car keys", "lake sunset", "fountain pen", "coins", "price tag", "receipt", "cheque book", "postage stamps", "cardboard boxes", "bank vault",
                  "government building", "newspaper", "canoe", "hourglass", "letters", "reviews stars", "gold trophy",
                  "nurse station", "delivery truck", "front desk", "mop bucket", "dog bed", "suitcase", "snowy road", "clean towels",
                  "medical chart", "dominoes", "desk nameplate", "phone on desk", "kitchen table", "desk telephone",
                  "coin jar", "paper forms", "stack of paper", "kitchen counter", "road sign", "handmade candles", "courthouse columns",
                  "adding machine", "steel safe", "signpost",
                  "neon sign", "van", "home office", "door lock", "snow shovel", "paper bag", "shopping basket", "window blinds",
                  "shop awning", "tool belt", "kraft paper", "wicker basket",
                  "striped awning", "ball of twine", "wooden counter"}


def visuals_warnings(d):
    """Flag risky photo searches in a podcast/Waypoint JSON before the ~30 min render (nightly.py check <json>)."""
    out = []
    for i, seg in enumerate(d.get("segments", [])):
        for q in seg.get("visuals", []):
            if any(r == q.lower().strip() or r in q.lower() for r in RISKY_SEARCHES):  # substring too: "bank vault door" hit "bank vault" (Nov 24)
                out.append(f"segment {i} ({seg.get('heading', '')[:30]}): '{q}' often pulls people/foreign text/off-topic photos")
        for line in seg.get("lines", []):
            card = line.get("card")
            if isinstance(card, dict):
                txt = json.dumps(card, ensure_ascii=False)
                bad = sorted({ch for ch in txt if ord(ch) > 0x2000 and ch not in "‘’“”–—…"})
                if bad:  # the card fonts have no arrows/symbols: "$100 → $84.50" rendered as a box (Nov 21)
                    out.append(f"segment {i}: card uses {''.join(bad)}, which the card font can't draw; write it in words")
    # The spoken host name must match the on-screen name in podcast_brands (Staffkin eps 1-4 said "I'm Sam"
    # while the screen showed "Eric"; caught Nov 23).
    try:
        from podcast_brands import BRANDS
        host = BRANDS.get(d.get("brand"), {}).get("host", {}).get("name")
    except Exception:
        host = None
    if host and not BRANDS[d["brand"]].get("solo"):
        import re as _re
        for i, seg in enumerate(d.get("segments", [])):
            for line in seg.get("lines", []):
                for m in _re.findall(r"\bI'm ([A-Z][a-z]+)\.", line.get("text", "") if line.get("who") == "host" else ""):
                    if m != host:
                        out.append(f"segment {i}: host says \"I'm {m}\" but the on-screen host name is {host}")
    return out


def cmd_check(args):
    for a in args:
        w = visuals_warnings(json.load(open(a)))
        print(json.dumps({"src": a, "visuals_warnings": w}, indent=1))


def cmd_render(pairs):
    env =dict(os.environ, VOICE_ENGINE=open(ENGINE_FILE).read().strip() if os.path.exists(ENGINE_FILE) else "auto")
    root = os.path.dirname(HERE); results = []
    for pair in pairs:
        src, out = pair.split("=", 1)
        k = kind(json.load(open(src))); t0 = time.time()
        try:
            if k == "short":
                rs = os.path.relpath(os.path.abspath(src), root); ro = os.path.relpath(os.path.abspath(out), root)
                subprocess.run(["bash", os.path.join(HERE, "make_video.sh"), rs, ro], check=True, env=env)
            elif k == "sleep":
                subprocess.run([sys.executable, "longform.py", src, out], check=True, cwd=HERE, env=env)
            else:
                subprocess.run([sys.executable, "podcast.py", src, out], check=True, cwd=HERE, env=env)
                subprocess.run([sys.executable, "podcast_shorts.py", src, out], check=True, cwd=HERE, env=env)
            r = {"src": src, "out": out, "ok": True, "seconds": round(time.time() - t0)}
            if k == "short":
                w = layout_warnings(json.load(open(src)))
                if w: r["layout_warnings"] = w
            elif k != "sleep":
                w = visuals_warnings(json.load(open(src)))
                if w: r["visuals_warnings"] = w
            results.append(r)
        except subprocess.CalledProcessError as e:
            results.append({"src": src, "out": out, "ok": False, "error": str(e)[:200]})
    print(json.dumps({"voice_engine": env["VOICE_ENGINE"], "results": results}, indent=1))


def cmd_qc(files):
    from PIL import Image
    rows, thumbs = [], []
    for f in files:
        try:
            dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f],
                                       capture_output=True, text=True).stdout.strip())
        except ValueError:
            rows.append({"file": f, "error": "unreadable"}); continue
        mb = os.path.getsize(f) / 1048576
        row = {"file": os.path.basename(f), "seconds": round(dur, 1), "MB": round(mb, 1), "over_99MB": mb > 99}
        try:  # a crashed render leaves a short video stream under full-length audio (Nov 1); flag it loudly
            vdur = float(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=duration",
                                         "-of", "csv=p=0", f], capture_output=True, text=True).stdout.strip())
            if vdur < dur - 1:
                row["BROKEN"] = f"video stream {vdur:.1f}s < audio {dur:.1f}s: the render crashed, check the render log"
        except ValueError:
            pass
        rows.append(row)
        for frac in (0.25, 0.7):
            tp = f"/tmp/qc_{len(thumbs)}.png"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(dur * frac), "-i", f, "-frames:v", "1",
                            "-vf", "scale=-2:360", tp])
            if os.path.exists(tp): thumbs.append(Image.open(tp).convert("RGB"))
    if thumbs:
        w = max(t.width for t in thumbs); cols = 4; h = 360
        sheet = Image.new("RGB", (w * cols, h * ((len(thumbs) + cols - 1) // cols)))
        for i, t in enumerate(thumbs): sheet.paste(t, ((i % cols) * w, (i // cols) * h))
        sheet.thumbnail((2400, 2400)); sheet.save(os.path.join(HERE, "qc.png"))
    print(json.dumps(rows, indent=1)); print("contact sheet: engine/qc.png" if thumbs else "no frames")


def cmd_photos(args):
    """Numbered contact sheet of every photo an episode used, to spot people / off-topic shots fast."""
    from PIL import Image, ImageDraw, ImageFont
    t = json.load(open(args[0])); seen = []
    if "shots" not in t and t.get("slug"):  # given the episode JSON (Nov 26): use its rendered timeline instead
        for pre in ("wp-", "pod-"):
            tl = os.path.join(HERE, "..", "media", f"{pre}{t['slug']}.timeline.json")
            if os.path.exists(tl): args[0] = tl; t = json.load(open(tl)); break
    if not t.get("shots"): sys.exit(f"no shots in {args[0]}: pass media/<wp-|pod-><slug>.timeline.json after rendering")
    for sh in t.get("shots", []):
        if sh["img"] and sh["img"] not in [s["img"] for s in seen]: seen.append(sh)
    f = ImageFont.truetype(os.path.join(HERE, "fonts", "Archivo.ttf"), 20); cols, tw, th = 10, 220, 138
    rows = (len(seen) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw, rows * (th + 24)), "white"); d = ImageDraw.Draw(sheet)
    for k, sh in enumerate(seen):
        im = Image.open(sh["img"]).convert("RGB"); im.thumbnail((tw - 4, th)); x, y = (k % cols) * tw, (k // cols) * (th + 24)
        sheet.paste(im, (x, y)); d.text((x + 2, y + th + 1), f"{k} {(sh['credit'] or {}).get('query', '')[:14]}", font=f, fill="black")
    out = os.path.join(HERE, "photos.png"); sheet.save(out)
    print(f"{len(seen)} photos -> engine/photos.png (block bad ones: nightly.py block {args[0]} <numbers>)")


def cmd_block(args):
    t = json.load(open(args[0])); seen = []
    if "shots" not in t and t.get("slug"):  # given the episode JSON (Nov 26): use its rendered timeline instead
        for pre in ("wp-", "pod-"):
            tl = os.path.join(HERE, "..", "media", f"{pre}{t['slug']}.timeline.json")
            if os.path.exists(tl): args[0] = tl; t = json.load(open(tl)); break
    if not t.get("shots"): sys.exit(f"no shots in {args[0]}: pass media/<wp-|pod-><slug>.timeline.json after rendering")
    for sh in t.get("shots", []):
        if sh["img"] and sh["img"] not in [s["img"] for s in seen]: seen.append(sh)
    new = [seen[int(i)]["credit"]["source"] for i in args[1:] if seen[int(i)].get("credit")]
    with open(os.path.join(HERE, "broll_block.txt"), "a") as fh:
        for u in new: fh.write(u + "\n")
    print(f"blocked {len(new)} photos; re-render the episode")


if __name__ == "__main__":
    cmd, args = sys.argv[1], sys.argv[2:]
    {"voices": cmd_voices, "render": cmd_render, "check": cmd_check, "qc": cmd_qc, "photos": cmd_photos, "block": cmd_block}[cmd](args)
