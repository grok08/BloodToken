# Optimizing o200k_base

[Complete results](COMPARISON.md) · [Raw runs](../results/comparison.json) · [Original study](REPORT.md)

## What was measured

The baseline is the executable saved before editing the implementation. Its source is in [before](../benchmarks/before). The new encoder only switches to the optimized merge path for o200k_base. GPT-2 and cl100k_base retain the old BPE algorithm. Their results are controls for variation in system load and small code generation differences.

The initial [stage profile](../results/stages.json) timed a version that emits piece boundaries instead of merging. On East Asian text this took 5.53 ms versus 131.56 ms for the full encoder. On mixed text it took 13.24 ms versus 182.55 ms. This is a stage comparison, not a precise allocation of CPU cycles. The profiles and benchmark runs are independent.

## How the encoder changed

* Each merge cell stores the token ID in 18 bits and its right edge's rank in the high bits. After merging, one range moves and only adjacent ranks are recalculated. Ties still favor the leftmost pair.
* A bounded direct-mapped cache reuses previously emitted ID ranges for repeated pieces within a single call. Each hit requires full byte equality. The cache starts empty for every encode, including warmups. No document content is saved across calls.
* [shortcuts.py](../tools/shortcuts.py) examines only the o200k vocabulary. For a valid two- or three-byte character represented by one token it checks that an internal merge sequence exists. It records which preceding and following bytes might allow a lower-ranked merge across a partial character. A crossing must contain either a proper prefix with the previous byte or a proper suffix with the next byte. If any such vocabulary token could win, encoding falls back to regular byte merges. Otherwise the character can be contracted immediately. Four-byte characters still take the general path.
* The additional table is 4.25 MiB and the cache uses up to 16,384 entries. This intentionally trades memory for speed. The CLI needs data/initial.bin for o200k_base. Existing installations can generate it with `.venv/bin/python tools/shortcuts.py`.

## Fairness and scope

The original East Asian and mixed groups were optimization targets. The separate east-dev and mixed-dev workloads use the complete development splits of the same six [UD treebanks](REPORT.md), downloaded after choosing the optimization. These are related sources, not an independent domain. No dataset-specific tokens or input hashes enter the encoder. The comparison checks every ID from the old binary, new binary, tiktoken list, tiktoken buffer and Hugging Face before timing. Input hashes and sample times are in comparison.json.

Each implementation runs alone in a fresh Linux process for a warmup and five in-memory encodes. Order is shuffled within blocks using a fixed seed. GPT-2 has three blocks for every interface. The two modern models use one block for every interface, with two extra blocks for the old and new Blood binaries and tiktoken buffer on o200k_base. Reported medians use all samples per interface. Peak RSS is the largest lifetime high-water mark across that interface's processes, measured by wait4. It includes loading, libraries, input, output and interpreter overhead. Startup and model loading are outside the timers. The results do not measure cold command latency. Timing varies with CPU load and power management.

The tiktoken native buffer avoids conversion to Python integers but still crosses the Python boundary. Hugging Face generates additional metadata. Blood returns a native 64-bit vector. These are application-level interface comparisons on this WSL machine, not a Rust versus Blood language benchmark. The private buffer API and serialized models are version-dependent. Ordinary UTF-8 input only. See [original environment and data sources](REPORT.md).

## Reproduce

From the repository root with the original WSL toolchain, create the Python environment as in [the setup instructions](REPORT.md), then run `bash rerun.sh`. The script builds both versions, prepares models and data, validates outputs, profiles the stages and writes fresh results. The original GPT-2 and multilingual samples remain in results.json and multilingual.json.

## Checks on variability and memory

The first cl100k_base East Asian measurement rose by 32.4% despite the unchanged merge algorithm. In [six paired follow-up blocks](../results/controls.json) with alternating order and 30 samples per binary, the medians were 136.18 and 136.06 ms. Latin changed from 90.55 to 91.51 ms and mixed from 143.63 to 145.02 ms. The original run is preserved in the table.

The wait4 launcher imposed an apparent 20.79 MiB floor on small native jobs. The published memory table therefore uses a [separate native measurement](../results/native_rss.json) with GNU time as a lightweight parent, one process per binary and input, using the same warmup and five encodes. The Python reference processes all exceeded that floor and retain their original values. Target native figures agreed within 0.14 MiB. Reproduction requires /usr/bin/time.

[Additional tests](../tests/test_shortcuts.py) shuffled all 5,115 eligible characters into four different contexts. Both binaries matched tiktoken. The [repeat stage profile](../results/stages-rerun.json) measures both binaries, separately from the benchmark.
