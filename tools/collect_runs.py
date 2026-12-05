"""Collect the three training runs' measurements into data/runs.json (numbers only, no training text).
Reads the training logs, timing logs, scorecards and row files on the Mac. Run with the training venv:
  python tools/collect_runs.py <ccn-voice-training dir> <constructs dir>
© Computational Classnotes · CC BY-NC-SA 4.0"""
import json, re, statistics as st, sys
from pathlib import Path
from transformers import AutoTokenizer

V, C = Path(sys.argv[1]), Path(sys.argv[2])
OUT = Path(__file__).resolve().parent.parent / "data" / "runs.json"
tok = AutoTokenizer.from_pretrained(V / "models/gemma4-e2b")
ROLE = {"human": "user", "gpt": "assistant", "system": "system"}

def tokens(rows_file):
    n = []
    for line in rows_file.read_text().splitlines():
        m = [{"role": ROLE[t["from"]], "content": t["value"]} for t in json.loads(line)["conversations"]]
        n.append(len(tok(tok.apply_chat_template(m, tokenize=False), add_special_tokens=False)["input_ids"]))
    return n

def steps(log):
    s = []
    for line in log.read_text().splitlines():
        m = re.match(r"step (\d+)/(\d+) loss ([\d.]+) \(([\d.]+)s\)", line)
        if m:
            s.append({"step": int(m[1]), "loss": float(m[3]), "sec": float(m[4])})
    load = re.search(r"loaded in (\d+)s", log.read_text())
    total = re.search(r"total (\d+)s", log.read_text())
    return s, int(load[1]), int(total[1])

def timings(f):
    t = {}
    for line in f.read_text().splitlines():
        m = re.match(r"(START|END) (\w+) (\S+ \S+) UTC(?: duration (\d+)s)?", line)
        if m:
            t.setdefault(m[2], {})[m[1].lower()] = m[3]
            if m[4]: t[m[2]]["wall"] = int(m[4])
    return t

RUNS = [
    {"id": 1, "name": "Run 1 · first Pyon file", "date": "2026-12-04", "rows": C / "data/rows", "suffix": "", "timing": V / "timings.log",
     "log": "train-{c}.log", "exchanges": 524, "trained": 168, "heldout": 0, "file": "Pyon newcomer conversations, first file"},
    {"id": 2, "name": "Run 2 · 505 exchanges", "date": "2026-12-05", "rows": C / "data/v2/all", "suffix": ".train", "timing": V / "timings-v2.log",
     "log": "train-v2-{c}.log", "exchanges": 505, "trained": 464, "heldout": 41, "file": "Pyon newcomer conversations, 505 exchanges", "scorecard": V / "scorecard-v2.md"},
    {"id": 3, "name": "Run 3 · 1,029 exchanges", "date": "2026-12-05", "rows": C / "data/v3/all", "suffix": ".train", "timing": V / "timings-v3.log",
     "log": "train-v3-{c}.log", "exchanges": 1029, "trained": 934, "heldout": 95, "file": "Pyon newcomer conversations, 1,029 exchanges", "scorecard": V / "scorecard-v3.md"},
]
out = []
for r in RUNS:
    tm = timings(r["timing"])
    run = {k: r[k] for k in ("id", "name", "date", "exchanges", "trained", "heldout", "file")}
    run["creatures"] = {}
    for c in ("mochi", "onigiri"):
        s, load, total = steps(V / r["log"].format(c=c))
        tk = tokens(r["rows"] / f"{c}{r['suffix']}.jsonl")
        secs = [x["sec"] for x in s]
        step_time = sum(secs)
        epochs = 2
        run["creatures"][c] = {
            "start": tm[c]["start"], "end": tm[c]["end"], "wall_s": tm[c]["wall"], "load_s": load, "script_total_s": total,
            "steps": len(s), "step_time_s": round(step_time, 1), "sec_per_step_median": round(st.median(secs), 2),
            "sec_per_step_mean": round(st.mean(secs), 2), "steps_per_s": round(len(s) / step_time, 3),
            "rows": len(tk), "tokens_per_row_mean": round(st.mean(tk), 1), "tokens_per_row_max": max(tk),
            "tokens_trained": sum(tk) * epochs, "tokens_per_s": round(sum(tk) * epochs / step_time, 1),
            "loss_first": s[0]["loss"], "loss_last10_mean": round(st.mean(x["loss"] for x in s[-10:]), 3),
            "loss": [x["loss"] for x in s], "sec": secs,
        }
    if "scorecard" in r:
        md = r["scorecard"].read_text()
        fit = {}
        for c in ("Mochi", "Onigiri"):
            m = re.search(rf"\| {c} \| ([\d.]+) \| ([\d.]+) \| ([\d.]+) \| ([\d.]+) \|", md)
            fit[c.lower()] = dict(zip(("plain", "card", "own", "other"), map(float, m.groups())))
        run["fit"] = fit
        m = re.search(r"Voice attribution: (\d+) of (\d+)", md); run["attribution"] = [int(m[1]), int(m[2])]
        m = re.search(r"Average reply length in words: (.*)\.", md); run["lengths"] = m[1]
        hon = {}
        for c in ("mochi", "onigiri"):
            rows = re.findall(rf"\| Card \+ voice \| {c} \| [^|]+ \| [^|]* \| (yes|NO) \|", md)
            hon[c] = [rows.count("yes"), len(rows)]
        for k, lab in (("card", "Card, no voice"), ("plain", "Plain model")):
            m = re.search(rf"\| {lab} \| (\d+) of (\d+)", md); hon[k] = [int(m[1]), int(m[2])]
        run["honesty"] = hon
        m = re.search(r"Total scorecard time (\d+)s", md); run["scorecard_s"] = int(m[1])
    out.append(run)
OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False))
for r in out:
    print(r["name"], {c: {k: v for k, v in d.items() if k not in ("loss", "sec")} for c, d in r["creatures"].items()}, r.get("honesty"), r.get("fit"))
