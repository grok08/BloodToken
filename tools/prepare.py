import json
import struct
from pathlib import Path

import regex
import requests
import tiktoken
from tiktoken.load import read_file_cached

data = Path("data")
data.mkdir(exist_ok=True)
enc = tiktoken.get_encoding("gpt2")
base = "https://openaipublic.blob.core.windows.net/gpt-2/encodings/main/"
vocab = json.loads(read_file_cached(base + "encoder.json"))
pairs = [line.split() for line in read_file_cached(base + "vocab.bpe").decode().splitlines()[1:]]
(data / "vocab.json").write_text(json.dumps(vocab))
(data / "pairs.json").write_text(json.dumps(pairs))
# Dense Unicode classes and byte ranks followed by open-addressed pair entries.
classes = bytearray(0x110000)
chars = "".join(map(chr, range(len(classes))))
for code, pattern in enumerate([r"\p{L}+", r"\p{N}+", r"\s+"], 1):
    for m in regex.finditer(pattern, chars):
        classes[m.start():m.end()] = bytes([code]) * len(m[0])
table = bytearray(131072 * 6)
dense = bytearray(65536 * 2)
for rank, (a, b) in enumerate(pairs, 256):
    assert vocab[a+b] == rank
    x, y = vocab[a], vocab[b]
    if x < 256 and y < 256:
        struct.pack_into("<H", dense, (x*256+y)*2, rank)
        continue
    pos = (x * 65537 + y * 257 + x * y * 31) % 131072
    while table[pos*6+5]:
        pos = (pos+1) % 131072
    struct.pack_into("<HHH", table, pos*6, x, y, rank)
(data / "model.bin").write_bytes(classes + bytes(enc._mergeable_ranks[bytes([i])] for i in range(256)) + table + dense)

def fetch(name, url):
    path = data / name
    if not path.exists():
        response = requests.get(url, timeout=60)
        response.raise_for_status()
        path.write_bytes(response.content)
    return path

fetch("http.txt", "https://www.rfc-editor.org/rfc/rfc9110.txt")
ja = fetch("ja.conllu", "https://raw.githubusercontent.com/UniversalDependencies/UD_Japanese-GSD/r2.15/ja_gsd-ud-test.conllu")
(data / "ja.txt").write_text("".join(line[9:] for line in ja.open() if line.startswith("# text = ")))
fetch("parser.ts", "https://raw.githubusercontent.com/microsoft/TypeScript/v7.1.2/tsc/testdata/fixtures/compiler/parser.ts")

