"""Run Qwen3-TTS on Kaggle's free GPU (2x T4) and bring the audio back.

    python3 kaggle_tts.py design voices/design.json voices/          # one-time: make the house voices
    python3 kaggle_tts.py clone jobs.json out_dir/                   # nightly: voice a batch of lines
    python3 kaggle_tts.py collect - cache_dir/                       # re-attach to the run pushed last
    python3 kaggle_tts.py recover 57 cache_dir/                      # get an older finished run's voices by version

jobs.json for clone: [{"id": "abc123", "voice": "af_bella", "text": "Hello there."}, ...]
Each job comes back as out_dir/<id>.wav (24 kHz mono). Voices are cloned from engine/voices/<voice>.wav
(fetched from the public repo on GitHub, so commit new voices before using them).

Needs the Kaggle API token in KAGGLE_API_TOKEN (or ~/.kaggle/access_token). Kaggle username: KAGGLE_USERNAME
(default vatsalthakkar1311). Exit code 0 = all jobs done; 2 = Kaggle unavailable / failed (caller falls back).
"""
import base64, json, os, re, shutil, subprocess, sys, tempfile, time, zipfile

USER = os.environ.get("KAGGLE_USERNAME", "vatsalthakkar1311").lower()
SLUG = os.environ.get("KAGGLE_TTS_SLUG", "snortlo-tts")
RAW = "https://raw.githubusercontent.com/vk1311/snortlo/main/engine/voices/"
MAX_WAIT = int(os.environ.get("KAGGLE_MAX_WAIT", "5400"))      # seconds to wait for a run (once it is running)
POLL_QUEUED, POLL_RUNNING, RATE_PAUSE = (int(x) for x in os.environ.get("KAGGLE_POLL", "60,120,600").split(","))   # seconds
QUEUE_MAX = int(os.environ.get("KAGGLE_QUEUE_MAX", "3600"))   # seconds to wait while the kernel sits QUEUED (Dec 5, 2026)

KERNEL = r'''
import base64, json, os, subprocess, sys, time, urllib.request, zipfile
t0 = time.time()
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--no-deps", "qwen-tts"], check=True)
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "transformers==4.57.3", "accelerate==1.12.0",
                "onnxruntime", "librosa", "soundfile", "einops", "sox"], check=True)
import torch, soundfile as sf, numpy as np
from qwen_tts import Qwen3TTSModel
cfg = json.loads(base64.b64decode("__CFG__").decode())
os.makedirs("/kaggle/working/out", exist_ok=True)
log = {"ok": [], "failed": [], "setup_s": round(time.time() - t0)}
if cfg["mode"] == "design":
    m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cuda:0", dtype=torch.float16)
    for key, v in cfg["voices"].items():
        try:
            w, sr = m.generate_voice_design(text=cfg["ref_text"], language="English", instruct=v["instruct"])
            sf.write(f"/kaggle/working/out/{key}.wav", w[0], sr); log["ok"].append(key)
        except Exception as e:
            log["failed"].append([key, repr(e)[:300]])
else:
    m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-Base", device_map="cuda:0", dtype=torch.float16)
    prompts = {}
    for v in sorted({j["voice"] for j in cfg["jobs"]}):
        p = f"/kaggle/working/{v}.wav"
        urllib.request.urlretrieve(cfg["raw"] + v + ".wav", p)
        prompts[v] = m.create_voice_clone_prompt(ref_audio=p, ref_text=cfg["ref_text"], x_vector_only_mode=False)
    by_voice = {}
    for j in cfg["jobs"]: by_voice.setdefault(j["voice"], []).append(j)
    for v, js in by_voice.items():
        for i in range(0, len(js), 8):                       # small batches keep T4 memory happy
            chunk = js[i:i + 8]
            try:
                ws, sr = m.generate_voice_clone(text=[j["text"] for j in chunk], language=["English"] * len(chunk),
                                                voice_clone_prompt=prompts[v])
                for j, w in zip(chunk, ws):
                    sf.write(f"/kaggle/working/out/{j['id']}.wav", w, sr); log["ok"].append(j["id"])
            except Exception as e:
                for j in chunk:
                    try:
                        w, sr = m.generate_voice_clone(text=j["text"], language="English", voice_clone_prompt=prompts[v])
                        sf.write(f"/kaggle/working/out/{j['id']}.wav", w[0], sr); log["ok"].append(j["id"])
                    except Exception as e2:
                        log["failed"].append([j["id"], repr(e2)[:300]])
log["total_s"] = round(time.time() - t0)
json.dump(log, open("/kaggle/working/out/_log.json", "w"))
with zipfile.ZipFile("/kaggle/working/tts_out.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for f in os.listdir("/kaggle/working/out"): z.write("/kaggle/working/out/" + f, f)
import shutil; shutil.rmtree("/kaggle/working/out")
print("DONE", json.dumps({k: (len(v) if isinstance(v, list) else v) for k, v in log.items()}))
'''


def kaggle(*args, timeout=600):
    r = subprocess.run(["kaggle", *args], capture_output=True, text=True, timeout=timeout)
    return r.returncode, (r.stdout + r.stderr).strip()


# Every push makes a new numbered version and Kaggle keeps each version's output, so status and downloads are pinned to
# OUR version ("user/slug/57"). Without the number Kaggle answers for the newest push: on Dec 25, 2026 a second push hid a
# finished 1,950-line run that way. The number is remembered here so `collect` can re-attach to the right run.
VERSION_FILE = os.environ.get("KAGGLE_VERSION_FILE", "/tmp/snortlo-kaggle-version")


def rate_limited(out): return "429" in out or "rate limit" in out.lower()


def ref(ver): return f"{USER}/{SLUG}/{ver}" if ver else f"{USER}/{SLUG}"


def download(ver, dl, tries=8, pause=600):
    """Fetch tts_out.zip for one version. Waits out a 429 instead of losing the run. Returns (zip path or None, message)."""
    zp, out = os.path.join(dl, "tts_out.zip"), ""
    for attempt in range(tries):
        code, out = kaggle("kernels", "output", ref(ver), "-p", dl, timeout=1800)
        if os.path.exists(zp): return zp, "ok"
        if not rate_limited(out): break
        if attempt < tries - 1:
            print(f"[kaggle] download of version {ver or 'latest'} rate limited, waiting {pause // 60} min (try {attempt + 1}/{tries})", file=sys.stderr, flush=True)
            time.sleep(pause)
    return None, out[-300:]


def unpack(zp, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    with zipfile.ZipFile(zp) as z: z.extractall(out_dir)
    return json.load(open(os.path.join(out_dir, "_log.json")))


def run(cfg, out_dir):
    """Push one GPU job, wait, download. Returns (ok, message)."""
    work = tempfile.mkdtemp(prefix="kgtts-")
    script = KERNEL.replace("__CFG__", base64.b64encode(json.dumps(cfg).encode()).decode())
    open(os.path.join(work, "run.py"), "w").write(script)
    json.dump({"id": f"{USER}/{SLUG}", "title": SLUG, "code_file": "run.py", "language": "python",
               "kernel_type": "script", "is_private": True, "enable_gpu": True, "enable_internet": True,
               # Dec 7, 2026: T4 sat QUEUED 4 nights running; KAGGLE_MACHINE_SHAPE lets a run try another GPU (e.g. NvidiaTeslaP100)
               "machine_shape": os.environ.get("KAGGLE_MACHINE_SHAPE", "NvidiaTeslaT4"),
               "dataset_sources": [], "competition_sources": [], "kernel_sources": []},
              open(os.path.join(work, "kernel-metadata.json"), "w"))
    ver = None
    if cfg.get("mode") == "collect":  # re-attach to a kernel that is already running (Nov 20: the voices process was killed mid-run)
        ver = cfg.get("version") or (open(VERSION_FILE).read().strip() if os.path.exists(VERSION_FILE) else None)
    else:
        code, out = kaggle("kernels", "push", "-p", work)
        if code != 0 or "error" in out.lower() and "successfully" not in out.lower():
            return False, "push failed: " + out[-400:]
        m = re.search(r"[Kk]ernel version (\d+)", out)
        ver = m.group(1) if m else None
        if ver: open(VERSION_FILE, "w").write(ver)
        elif os.path.exists(VERSION_FILE): os.remove(VERSION_FILE)   # never collect an older run by mistake
        print(f"[kaggle] pushed version {ver or 'unknown'}, {len(cfg.get('jobs', []))} lines", file=sys.stderr, flush=True)
    # big nights (sleep story + podcast) take ~5 s per line on the T4; scale the wait so a slow run isn't logged as "Kaggle down"
    wait = max(MAX_WAIT, 900 + 8 * len(cfg.get("jobs", [])))
    # Dec 5, 2026: the GPU queue held the kernel QUEUED for the whole 6,868 s budget (then again on the retry).
    # Queue time now has its own cap (QUEUE_MAX), and the run budget only starts once the kernel leaves the queue,
    # so a stuck queue falls back sooner while a slow but running batch still gets its full time.
    t0 = t_run = last = time.time(); status = ""; queued = True; odd = 0
    while True:
        # Few calls: ~200 status calls on Dec 25, 2026 got the whole account rate limited (429) for 8+ hours.
        # Every 60 s while queued, every 2 min once it runs.
        time.sleep(POLL_QUEUED if queued else POLL_RUNNING)
        code, status = kaggle("kernels", "status", ref(ver))
        m = re.search(r'has status "([^"]+)"', status); s = (m.group(1) if m else "").lower()
        if time.time() - last >= 290:  # progress line every ~5 min, so a background log shows it's alive
            last = time.time()
            print(f"[kaggle] {int(time.time() - t0)}s, {len(cfg.get('jobs', []))} lines: {status.strip()[-80:]}", file=sys.stderr, flush=True)
        if not s:
            # No status in the answer: a 429, a 5xx or a network blip. The run itself is fine, so keep waiting; a 429 gets a long pause.
            if rate_limited(status): time.sleep(RATE_PAUSE)
            else:
                odd += 1
                if odd == 3 and ver:   # this account or CLI may not take a version number here: ask without it
                    print(f"[kaggle] no status for version {ver}, asking for the latest run instead: {status[-120:]}", file=sys.stderr, flush=True)
                    ver = None
                elif odd >= 10: return False, "no status from Kaggle: " + status[-300:]
        else:
            odd = 0
            if queued and "queued" not in s: queued, t_run = False, time.time()
            if "complete" in s: break
            if "error" in s or "cancel" in s: return False, "run failed: " + status[-300:]
        if queued and time.time() - t0 > QUEUE_MAX:
            return False, f"still queued after {QUEUE_MAX}s ({status[-120:]})"
        if not queued and time.time() - t_run > wait:
            return False, f"timed out after {wait}s of running ({status[-120:]})"
    dl = tempfile.mkdtemp(prefix="kgout-")
    zp, out = download(ver, dl)
    if not zp and ver and not rate_limited(out):   # version number refused: the newest output is ours unless someone pushed since
        zp, out = download(None, dl, tries=2)
    if not zp:
        # the run is finished and its voices are still on Kaggle under this version: `recover` gets them later
        return False, f"no output zip (version {ver or 'unknown'} is finished, get it later with recover): " + out
    log = unpack(zp, out_dir)
    shutil.rmtree(work, ignore_errors=True); shutil.rmtree(dl, ignore_errors=True)
    if log["failed"] and not log["ok"]:
        return False, f"all jobs failed: {log['failed'][:2]}"
    return True, f"{len(log['ok'])} ok, {len(log['failed'])} failed, {log['total_s']}s on Kaggle"


if __name__ == "__main__":
    mode, src, out_dir = sys.argv[1:4]
    if mode == "recover":
        # python3 kaggle_tts.py recover <version> <cache_dir>: get the voices of an OLDER finished run (each push prints its
        # version number) without a new run. File names are the cache keys, so `nightly.py voices` then finds those lines cached.
        dl = tempfile.mkdtemp(prefix="kgout-"); zp, msg = download(src, dl, tries=1)
        if not zp: print("FAILED " + msg); sys.exit(2)
        log = unpack(zp, out_dir); print(f"OK recovered version {src}: {len(log['ok'])} lines"); sys.exit(0)
    if mode == "collect":
        # python3 kaggle_tts.py collect - <cache_dir>: wait for the running kernel, download its wavs into the voice cache,
        # then rerun `nightly.py voices` (everything is cached, so no new Kaggle run). Use it if the voices process dies.
        ok, msg = run({"mode": "collect", "jobs": []}, out_dir)
        print(("OK " if ok else "FAILED ") + " ".join(msg.split())); sys.exit(0 if ok else 2)
    if mode == "design":
        d = json.load(open(src))
        cfg = {"mode": "design", "ref_text": d["ref_text"], "voices": d["voices"]}
    else:
        design = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "voices", "design.json")))
        cfg = {"mode": "clone", "ref_text": design["ref_text"], "raw": RAW, "jobs": json.load(open(src))}
    ok, msg = run(cfg, out_dir)
    print(("OK " if ok else "FAILED ") + " ".join(msg.split()))
    sys.exit(0 if ok else 2)
