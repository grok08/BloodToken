# BloodToken

See the [optimized results](docs/COMPARISON.md) and [profiling notes](docs/OPTIMIZATION.md). Run `bash rerun.sh` to repeat the full comparison.

A native Blood encoder for GPT-2, cl100k_base and o200k_base ordinary text. It takes valid UTF-8 and returns token IDs. It needs only the compiled binary and a prepared model at runtime. Python prepares the model and runs comparisons.

See the [multilingual benchmark and setup](docs/REPORT.md) for cl100k_base and o200k_base, including peak memory and correctness checks.

## Repository guide

| Folder | Contents |
|---|---|
| [src](src) | Native Blood tokenizer and package manifest |
| [tools](tools) | Model preparation and dataset downloads |
| [tests](tests) | Token parity and Unicode shortcut checks |
| [benchmarks](benchmarks) | Timing, memory, profiling and [original implementation](benchmarks/before) |
| [docs](docs) | Benchmark reports and optimization notes |
| [results](results) | Raw samples, memory measurements and input hashes |

Run the shell scripts from the repository root. Use `bash build.sh` to compile, `bash check.sh` for the multilingual checks and benchmark, or `bash rerun.sh` to reproduce the full comparison.

## Reproduce GPT-2 on Linux or WSL

Use Blood 0.0.19, Clang 21, uv and Python 3.12. The build script looks in the existing area51-tsblood tool cache first, then PATH. Run from the repository root.

```sh
uv venv --python 3.12
uv pip install -r requirements.txt
.venv/bin/python tools/prepare.py
bash build.sh
./bloodtoken data/ja.txt 0 | head
.venv/bin/python benchmarks/benchmark.py
```

Preparation downloads the public GPT-2 vocabulary and merges via tiktoken, then builds a local binary table. Regenerate it after changing the layout. Only use trusted, locally prepared tables. The CLI prints one ID per line with 0, or elapsed nanoseconds per encoding with a positive repetition count.

## Original GPT-2 measurements

Median elapsed milliseconds for a single complete input on Ubuntu WSL. Lower is faster. See [raw samples and input hashes](results/results.json).

| Input | Bytes | IDs | BloodToken | tiktoken list | tiktoken buffer | HF Tokenizers |
|---|---:|---:|---:|---:|---:|---:|
| [RFC 9110 HTTP Semantics](https://www.rfc-editor.org/rfc/rfc9110.txt) | 502941 | 145934 | 12.179 | 32.812 | 29.155 | 196.661 |
| [TypeScript parser fixture](https://github.com/microsoft/TypeScript/blob/v7.1.2/tsc/testdata/fixtures/compiler/parser.ts) | 539685 | 231094 | 15.014 | 49.029 | 47.238 | 272.425 |
| [Japanese GSD test sentences](https://github.com/UniversalDependencies/UD_Japanese-GSD/tree/r2.15) | 62803 | 31100 | 4.324 | 5.952 | 5.531 | 23.855 |

The TypeScript input came from the local 7.1.2 source archive. Preparation fetches the corresponding raw file if missing. Japanese input joins the text fields with their original line endings. Datasets and weights stay outside Git.

The harness checks every ID against tiktoken encode_ordinary before timing, including a seeded mixed Unicode case and empty input. It runs three shuffled rounds, each with one warmup and five measured encodes per implementation. Model loading, process startup, input reads and printing are excluded. The benchmark measures repeated warm single-document encoding. Results vary with system load.

Blood returns a native vector of 64-bit IDs. tiktoken 0.14.0 returns a Python list or a zero-copy view over its native 32-bit buffer via a private API. Hugging Face tokenizers 0.22.2 uses ByteLevel without a prefix space and BPE with the same merge order. Its Python encode call builds additional metadata and the timer includes extracting IDs. These interfaces do different amounts of work. The ratios do not isolate language performance.

## Implementation and limits

Blood scans Unicode classes, handles GPT-2 contractions and whitespace, then greedily merges the lowest-ranked adjacent pair, resolving ties left to right. The [initial run](results/baseline.json) used a hash table for every lookup. The current version directly indexes byte pairs and caches adjacent ranks for pieces at least 12 bytes long. After merging, only the two neighboring ranks need recomputation.

The encoder has quadratic worst-case work on long individual pieces. Unicode versions can differ across libraries. Special markers are ordinary text. There is no decoder, streaming API, or training. The tests establish agreement on these inputs only.

