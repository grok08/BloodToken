#!/usr/bin/env bash
set -euo pipefail
python=.venv/bin/python
"$python" tools/models.py
"$python" tools/shortcuts.py
"$python" tools/corpus.py
bash build.sh
"$python" tests/verify.py
"$python" benchmarks/multilingual.py
