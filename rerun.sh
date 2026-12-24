#!/usr/bin/env bash
set -euo pipefail
py=.venv/bin/python
"$py" prepare.py
"$py" models.py
"$py" shortcuts.py
"$py" corpus.py
"$py" holdout.py
bash build.sh
(cd before && bash ../build.sh)
cp before/bloodtoken data/before
"$py" verify.py
"$py" test_shortcuts.py
"$py" profile_stages.py
"$py" compare.py
"$py" controls.py
"$py" rss.py
"$py" report.py
