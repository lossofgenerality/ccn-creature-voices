#!/usr/bin/env python3
"""Build index.html and sw.js from tools/app_template.html, tools/paper.html, tools/gemma4-note.html and data/*.json.
Run after any change: python3 tools/diagrams.py && python3 tools/make_app.py
© Computational Classnotes · CC BY-NC-SA 4.0"""
import hashlib, json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
runs = json.loads((ROOT / "data/runs.json").read_text())
profile = json.loads((ROOT / "data/profile-run3.json").read_text())
updated = datetime.now(timezone.utc).strftime("%-d %B %Y, %H:%M UTC")
html = (ROOT / "tools/app_template.html").read_text()
html = (html.replace("__PAPER__", (ROOT / "tools/paper.html").read_text())
            .replace("__GEMMA4__", (ROOT / "tools/gemma4-note.html").read_text())
            .replace("__RUNS__", json.dumps(runs, ensure_ascii=False, separators=(",", ":")))
            .replace("__PROFILE__", json.dumps(profile, separators=(",", ":")))
            .replace("__UPDATED__", updated))
(ROOT / "index.html").write_text(html)
h = hashlib.sha256(html.encode() + b"".join(p.read_bytes() for p in sorted((ROOT / "diagrams").glob("*.svg")))).hexdigest()[:10]
sw = (ROOT / "tools/sw_template.js").read_text().replace("__VERSION__", "creaturevoices-" + h)
(ROOT / "sw.js").write_text(sw)
print("built index.html and sw.js", h, updated)
