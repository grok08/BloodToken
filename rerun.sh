#!/usr/bin/env bash
set -euo pipefail
py=.venv/bin/python
"$py" tools/prepare.py
"$py" tools/models.py
"$py" tools/shortcuts.py
"$py" tools/corpus.py
"$py" tools/holdout.py
bash build.sh
(cd benchmarks/before && bash ../../build.sh .)
cp benchmarks/before/bloodtoken data/before
"$py" tests/verify.py
"$py" tests/test_shortcuts.py
"$py" benchmarks/profile_stages.py
"$py" benchmarks/compare.py
"$py" benchmarks/controls.py
"$py" benchmarks/rss.py
"$py" benchmarks/report.py
"$py" benchmarks/charts.py
