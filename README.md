# BloodToken

[![Runtime written in Blood](docs/charts/blood.svg)](src) &nbsp; [Encoder](src/main.blood) · [Unicode splitting](src/modern.blood) · [Optimized merges](src/fast.blood) · [Full results](docs/COMPARISON.md)

BloodToken is a **byte-pair encoder written in Blood** for GPT-2, `cl100k_base` and `o200k_base`. It reads UTF-8 text and returns token IDs. Once the model tables are prepared, the native executable runs without Python.

**All 4,851,611 token IDs matched** across the original and optimized BloodToken binaries, both tiktoken interfaces and Hugging Face Tokenizers in 11 encoding and dataset combinations.

## How fast is it?

On the three main `o200k_base` workloads, BloodToken encoded text **1.79–2.14× as fast as tiktoken’s buffer interface**. On East Asian text, for example, the same 504,396 tokens took 65.46 ms with BloodToken and 139.87 ms with tiktoken.

![Median encoding times for BloodToken, tiktoken buffer and Hugging Face in milliseconds. Latin 70.66, 126.45, 1184.76. East Asian 65.46, 139.87, 990.06. Mixed 117.08, 211.94, 1576.82.](docs/charts/speed.svg)

Each row group compares the same document across implementations. The documents differ in size and language.

| Dataset | Languages | UTF-8 size | Tokens |
|---|---|---:|---:|
| Latin | English, Spanish | 2.21 MB | 492,261 |
| East Asian | Japanese, Chinese, Korean | 1.75 MB | 504,396 |
| Mixed | Hindi, Arabic, Russian | 3.60 MB | 521,894 |

The advantage varied by encoding. On the East Asian input with `cl100k_base`, tiktoken’s buffer took **123.41 ms** and BloodToken took **142.87 ms** in the main run. See [all timings, including GPT-2 and the Python list interface](docs/COMPARISON.md) and [follow-up checks for timing variability](docs/OPTIMIZATION.md#checks-on-variability-and-memory).

## What changed in the encoder?

Profiling showed that splitting the East Asian text into pieces took about 5.5 ms of a 132 ms run. We focused on the work that followed. The optimized encoder stores token IDs and merge priorities together, reuses repeated pieces within a document and skips intermediate byte merges when the vocabulary and neighboring bytes make that safe.

![BloodToken median encoding time fell from 112.47 to 70.66 ms on Latin, 160.09 to 65.46 ms on East Asian, and 351.29 to 117.08 ms on mixed text.](docs/charts/optimization.svg)

Encoding time fell **59% on East Asian text** and **67% on mixed text**. On [held-out sentences](docs/COMPARISON.md) from the same collections, the reductions were 60% and 53%. The cache starts empty for every encode.

[Original Blood source](benchmarks/before) · [Optimized merge loop](src/fast.blood) · [Profiling and correctness checks](docs/OPTIMIZATION.md)

## What did the speedup cost?

The extra lookup table and cache added **about 5 MiB** to BloodToken’s peak memory on each main workload. On mixed text, peak memory rose from 26.37 to 31.19 MiB. The tiktoken buffer process peaked at 100.88 MiB and Hugging Face at 473.84 MiB.

![Peak resident memory in MiB for BloodToken before and after optimization, tiktoken buffer and Hugging Face. Latin 24.65, 29.30, 100.39, 395.33. East Asian 24.31, 29.19, 96.12, 297.90. Mixed 26.37, 31.19, 100.88, 473.84.](docs/charts/memory.svg)

### How to read these measurements

- **Timing** uses median warm encodes on an Intel Core Ultra 7 155H under Ubuntu WSL. The timer excludes process startup, file reads, model loading and printing.
- **Memory** measures the whole process, including startup, model loading, inputs, outputs and the Python runtime where used.
- **Interfaces** differ. Blood returns a native vector. tiktoken exposes a buffer through a private Python API. Hugging Face also creates metadata and extracts IDs into a Python list. The results describe these interfaces on one machine.

[All results](docs/COMPARISON.md) · [Method](docs/OPTIMIZATION.md) · [Dataset sources](docs/REPORT.md#data) · [Raw timings](results/comparison.json) · [Native memory readings](results/native_rss.json)

## Try BloodToken

Use Linux or WSL with Blood 0.0.19, Clang 21, uv and Python 3.12. Run these commands from the repository root. Model preparation downloads public vocabulary files on the first run.

```sh
uv venv --python 3.12
uv pip install -r requirements.txt
.venv/bin/python tools/models.py
.venv/bin/python tools/shortcuts.py
bash build.sh
printf 'Hello, 世界!' > data/example.txt
./bloodtoken data/example.txt 0 o200k_base
```

Use `0` to print one ID per line or a positive number to time that many encodes in nanoseconds after one warmup. For `cl100k_base`, change the final argument. For GPT-2, first run `.venv/bin/python tools/prepare.py` and use `gpt2`.

The encoder handles ordinary text only. It treats special markers as text and has no decoder, training or streaming API. Very long individual pieces can take quadratic time. Use trusted model tables.

## Reproduce the study

| Command | What it does |
|---|---|
| `bash check.sh` | Prepare both modern encodings, build, check token IDs and benchmark multilingual text |
| `bash rerun.sh` | Rebuild both versions, run all comparisons and refresh the reports and graphs. Requires GNU time |
| `.venv/bin/python benchmarks/charts.py` | Redraw the charts from saved JSON without rerunning the benchmarks |

## Repository guide

| Folder | Contents |
|---|---|
| [src](src) | Blood runtime, CLI and package manifest |
| [tools](tools) | Python scripts for preparing models and downloading datasets |
| [tests](tests) | Token parity and Unicode shortcut checks |
| [benchmarks](benchmarks) | Original encoder, measurement harness and chart generator |
| [docs](docs) | Comparison, optimization notes and [original multilingual study](docs/REPORT.md) |
| [results](results) | Raw samples, peak memory and input hashes |

GitHub’s [Linguist registry](https://github.com/github-linguist/linguist/blob/main/lib/linguist/languages.yml) currently omits `.blood` files. The sidebar counts the Python and Shell tooling. The [runtime source](src) is entirely Blood.
