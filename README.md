# Creature Voices · 声

An installable reader app from Computational Classnotes, modelled on Han Kitab and Fugue Blade, about how CCN trained Mochi and Onigiri's voices on a small open model on a Mac mini:

1. **The paper**, *Two voices on a small open model*: the system, the data, training on Apple silicon, the scorecard, the identity switch, and what is still missing.
2. **Build reports** for the three training runs (4 and 5 December 2026): timings, throughput, loss curves, scorecards, and a GPU profile of the last run's settings.
3. **String diagrams** of the pipeline, an adapted layer, answering a newcomer, and the three set-ups compared, in the notation of CCN String Diagrams.

## Files

| Path | What |
|---|---|
| `index.html`, `sw.js` | The app, built by `python3 tools/make_app.py` from `tools/app_template.html`, `tools/paper.html` and `data/*.json`. Rebuild after every change. |
| `tools/paper.html` | The paper's text. |
| `tools/diagrams.py` → `diagrams/*.svg` | The string diagrams. |
| `tools/collect_runs.py` → `data/runs.json` | Numbers from the training logs, timing logs and scorecards on the Mac (needs the training environment and model). |
| `data/profile-run3.json` | GPU busy %, GPU memory and CPU, sampled every 2 s during 40 steps with run 3's settings. |
| `manifest.webmanifest`, icons | Installation. |

## Rights

- The team's training text and the trained adapters are not in this repository and are not published.
- © Computational Classnotes · CC BY-NC-SA 4.0.
- The paper and app text were drafted with Claude and are not to be used as model training data.

Last updated: 5 December 2026, 15:30 UTC
