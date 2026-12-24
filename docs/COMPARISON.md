# Before and after on the same machine

All five interfaces returned matching IDs on each row. The comparison covers 4,851,611 IDs. See [method and limitations](OPTIMIZATION.md) and [all samples](../results/comparison.json).

## Median encoding time in ms

| Encoding / dataset | Before | After | Change | tiktoken buffer | tiktoken list | Hugging Face |
|---|---:|---:|---:|---:|---:|---:|
| o200k_base/asian.txt | 160.09 | 65.46 | -59.1% | 139.87 | 150.44 | 990.06 |
| o200k_base/mixed.txt | 351.29 | 117.08 | -66.7% | 211.94 | 210.77 | 1576.82 |
| o200k_base/east-dev.txt | 28.93 | 11.71 | -59.5% | 26.33 | 27.97 | 93.49 |
| o200k_base/mixed-dev.txt | 148.54 | 70.07 | -52.8% | 132.63 | 144.74 | 1063.95 |
| o200k_base/latin.txt | 112.47 | 70.66 | -37.2% | 126.45 | 155.07 | 1184.76 |
| cl100k_base/latin.txt | 124.12 | 135.42 | +9.1% | 191.70 | 226.12 | 1229.57 |
| cl100k_base/asian.txt | 107.89 | 142.87 | +32.4% | 123.41 | 134.13 | 745.74 |
| cl100k_base/mixed.txt | 148.08 | 143.41 | -3.2% | 271.99 | 293.04 | 1873.07 |
| gpt2/http.txt | 13.06 | 12.57 | -3.7% | 30.72 | 33.66 | 219.62 |
| gpt2/parser.ts | 14.06 | 13.54 | -3.7% | 38.28 | 42.02 | 202.53 |
| gpt2/ja.txt | 3.41 | 3.41 | -0.1% | 4.30 | 4.49 | 13.31 |

## Peak resident memory in MiB

BloodToken uses the separate [GNU time run](../results/native_rss.json) to avoid a 20.79 MiB launcher floor. Reference peaks use wait4. See the method notes.

| Encoding / dataset | Before | After | Change | tiktoken buffer | tiktoken list | Hugging Face |
|---|---:|---:|---:|---:|---:|---:|
| o200k_base/asian.txt | 24.31 | 29.19 | +20.1% | 96.12 | 110.66 | 297.90 |
| o200k_base/mixed.txt | 26.37 | 31.19 | +18.3% | 100.88 | 116.30 | 473.84 |
| o200k_base/east-dev.txt | 16.05 | 20.88 | +30.1% | 94.24 | 94.37 | 266.01 |
| o200k_base/mixed-dev.txt | 22.42 | 27.07 | +20.7% | 98.72 | 107.14 | 383.35 |
| o200k_base/latin.txt | 24.65 | 29.30 | +18.9% | 100.39 | 112.53 | 395.33 |
| cl100k_base/latin.txt | 25.34 | 25.35 | +0.0% | 65.72 | 81.20 | 381.57 |
| cl100k_base/asian.txt | 27.92 | 28.05 | +0.5% | 65.70 | 83.91 | 310.19 |
| cl100k_base/mixed.txt | 37.20 | 37.21 | +0.0% | 73.59 | 110.42 | 533.35 |
| gpt2/http.txt | 6.26 | 6.27 | +0.2% | 49.66 | 49.62 | 120.34 |
| gpt2/parser.ts | 7.54 | 7.64 | +1.3% | 49.60 | 49.57 | 127.92 |
| gpt2/ja.txt | 4.33 | 4.21 | -2.8% | 49.56 | 49.56 | 56.70 |

## Stability of o200k_base results

Each entry reports the median time in ms for one block of five warm encodes.

| Dataset | Before | After | tiktoken buffer |
|---|---|---|---|
| o200k_base/asian.txt | 189.60, 160.09, 149.99 | 71.55, 64.94, 59.29 | 124.59, 139.87, 143.84 |
| o200k_base/mixed.txt | 287.61, 357.65, 366.97 | 117.08, 88.93, 142.62 | 211.94, 198.56, 314.39 |
| o200k_base/east-dev.txt | 28.25, 28.93, 29.48 | 12.52, 11.47, 11.30 | 26.51, 27.26, 25.42 |
| o200k_base/mixed-dev.txt | 148.64, 148.44, 144.30 | 71.64, 69.53, 69.81 | 133.90, 133.06, 132.60 |
| o200k_base/latin.txt | 112.47, 117.96, 108.84 | 57.80, 73.06, 74.30 | 132.92, 122.36, 125.61 |
