"""Choose tonight's experiment settings and write the scoreboard.
Usage: python3 engine/pick.py story|meme|sleep [YYYY-MM-DD]   -> prints JSON {variable: arm}, and rewrites experiments/REPORT.md"""
import csv, json, math, os, random, sys, datetime as dt

ARMS = json.load(open("experiments/arms.json")); LOG = "experiments/log.csv"
OVR = "experiments/overrides.json"   # owner-approved temporary overrides (see the file's _about)

def today_halifax():
    try:
        from zoneinfo import ZoneInfo
        return dt.datetime.now(ZoneInfo("America/Halifax")).date().isoformat()
    except Exception:
        return (dt.datetime.utcnow() - dt.timedelta(hours=4)).date().isoformat()

def overrides(series, day=None):
    """-> (forced {var: arm}, blocked {var: [arms]}) for tonight."""
    day = day or today_halifax(); forced, blocked = {}, {}
    if not os.path.exists(OVR): return forced, blocked
    for o in json.load(open(OVR)).get("overrides", []):
        active = o["from"] <= day <= o["until"]
        if active: forced.update(o.get(series, {}))
        else:
            for var, arms in o.get("window_only", {}).get(series, {}).items():
                blocked.setdefault(var, []).extend(arms)
    return forced, blocked

def _fill(series, var):
    """Older meme rows predate the meme_source arm (Dec 3, 2026): drawn unless template was true."""
    if series == "meme" and "meme_source" not in var:
        var = dict(var, meme_source="template" if var.get("template") else "drawn")
    return var

def metric(series): return ARMS.get("metric_by_series", {}).get(series, ARMS["metric"])

def scored_rows(series):
    """Score per video = log(1 + views) x sqrt(% watched / 100) (Vatsal approved Dec 1, 2026: judge on views AND
    how much people watch). % watched is capped at 150 (short memes loop past 100%) and the square root keeps
    retention from swamping views. Videos with no retention yet get the series' average, so they're neither
    punished nor boosted."""
    if not os.path.exists(LOG): return []
    raw = []
    for r in csv.DictReader(open(LOG)):
        v = r.get(metric(series)) or ""
        if r["series"] == series and v.strip():
            pct = (r.get("avg_view_pct") or "").strip()
            raw.append((_fill(series, json.loads(r["variants"] or "{}")), float(v), min(float(pct), 150.0) if pct else None))
    known = [p for _, _, p in raw if p is not None]
    avg = sum(known) / len(known) if known else 100.0
    return [(var, math.log1p(v) * math.sqrt((p if p is not None else avg) / 100.0)) for var, v, p in raw]

def stats(series):
    rows = scored_rows(series); table = {}
    for var, arms in ARMS[series].items():
        table[var] = {}
        for a in arms:
            xs = [s for v, s in rows if v.get(var) == a]
            table[var][json.dumps(a)] = (len(xs), sum(xs) / len(xs) if xs else None)
    return table

def retention_stats(series):
    """Report column: average % of each video watched per arm, from YouTube Analytics."""
    if not os.path.exists(LOG): return {}
    rows = [(_fill(series, json.loads(r["variants"] or "{}")), float(r["avg_view_pct"])) for r in csv.DictReader(open(LOG))
            if r["series"] == series and (r.get("avg_view_pct") or "").strip()]
    out = {}
    for var, arms in ARMS[series].items():
        for a in arms:
            xs = [p for v, p in rows if v.get(var) == a]
            out[(var, json.dumps(a))] = (len(xs), sum(xs) / len(xs) if xs else None)
    return out

def pick(series, day=None):
    t = stats(series); choice = {}; forced, blocked = overrides(series, day)
    for var, arms in ARMS[series].items():
        if var in forced: choice[var] = forced[var]; continue
        arms = [a for a in arms if a not in blocked.get(var, [])]
        under = [a for a in arms if t[var][json.dumps(a)][0] < ARMS["min_samples"]]
        if under and random.random() < 0.6: choice[var] = random.choice(under)        # still learning: try unknowns
        elif random.random() < ARMS["explore_rate"]: choice[var] = random.choice(arms)  # keep exploring
        else:
            known = [a for a in arms if t[var][json.dumps(a)][1] is not None]
            choice[var] = max(known, key=lambda a: t[var][json.dumps(a)][1]) if known else random.choice(arms)
    return choice

def report():
    lines = [f"# Snortlo experiment scoreboard", f"_updated {dt.date.today()} · score = average of log(1 + {ARMS['metric']}) x sqrt(% watched / 100) on YouTube (views AND watching, since Dec 1, 2026), higher is better_",
             "_ret = average % of the video watched (YouTube Analytics, lifetime; capped at 150% in the score). Videos without retention yet use the series average._", ""]
    # Dec 8, 2026: sleep stories were stopped by Vatsal on Dec 5, so the scoreboard no longer shows them
    names = {"story": "stories", "meme": "memes"}
    for series in [x for x in names if x in ARMS]:
        lines += [f"## {names[series]}", ""]
        ret = retention_stats(series)
        for var, arms in stats(series).items():
            ranked = sorted(arms.items(), key=lambda kv: -(kv[1][1] or -1))
            def cell(a, n, m):
                rn, rm = ret.get((var, a), (0, None))
                return f"**{json.loads(a)}** {('%.2f' % m) if m is not None else '–'} (n={n})" + (f", ret {rm:.0f}% (n={rn})" if rm is not None else "")
            cells = [cell(a, n, m) for a, (n, m) in ranked]
            lines.append(f"- {var}: " + " · ".join(cells))
        lines.append("")
    open("experiments/REPORT.md", "w").write("\n".join(lines))

if __name__ == "__main__":
    series = sys.argv[1] if len(sys.argv) > 1 else "story"
    day = sys.argv[2] if len(sys.argv) > 2 else None   # optional YYYY-MM-DD, for testing
    report(); print(json.dumps(pick(series, day)))
