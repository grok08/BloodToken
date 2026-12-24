#!/usr/bin/env bash
set -euo pipefail
python=.venv/bin/python
"$python" models.py
"$python" shortcuts.py
"$python" corpus.py
bash build.sh
"$python" verify.py
"$python" multilingual.py
