import hashlib
import json
import random
import statistics
import subprocess
import time
from pathlib import Path

import tiktoken
import tokenizers
from tokenizers import Tokenizer, models, pre_tokenizers

data = Path("data")
tk = tiktoken.get_encoding("gpt2")
hf = Tokenizer(models.BPE(json.loads((data/"vocab.json").read_text()),
                          [tuple(p) for p in json.loads((data/"pairs.json").read_text())]))
hf.pre_tokenizer = pre_tokenizers.ByteLevel(add_prefix_space=False)
def buffer_ids(text):
    return memoryview(tk._core_bpe.encode_to_tiktoken_buffer(text, set())).cast("B").cast("I")

def huggingface(text):
    return hf.encode(text, add_special_tokens=False).ids

def blood(path, runs):
    return list(map(int, subprocess.check_output(["./bloodtoken", path, str(runs)]).split()))

def verify(path):
    text = path.read_bytes().decode()
    expected = tk.encode_ordinary(text)
    for name, actual in [("blood", blood(path, 0)), ("hf", huggingface(text)), ("buffer", list(buffer_ids(text)))]:
        if expected != actual:
            i = next((i for i,(a,b) in enumerate(zip(expected,actual)) if a!=b), min(len(expected),len(actual)))
            raise ValueError((path,name,i,expected[i:i+10],actual[i:i+10]))
    return text, len(expected)

rng = random.Random(42)
edge = data/"edge.txt"
edge.write_text("I'm he'll you've we're can't  123\r\n日🎉 हिंदी αβ 𝟙 <|endoftext|>\t\n" +
                "".join(rng.choices("ab'  \r\n\t😅漢é⁵!?0\u00a0", k=12000)))
verify(edge)
edge.write_text("")
verify(edge)
report = dict(tiktoken=tiktoken.__version__, tokenizers=tokenizers.__version__, results={})
for name in ["http.txt","parser.ts","ja.txt"]:
    path = data/name
    text, count = verify(path)
    samples = {k:[] for k in ["blood","tiktoken","buffer","huggingface"]}
    for _ in range(3):
        order = list(samples)
        rng.shuffle(order)
        for key in order:
            if key == "blood":
                samples[key].extend(blood(path,5))
                continue
            encode = {"tiktoken":tk.encode_ordinary,"buffer":buffer_ids,"huggingface":huggingface}[key]
            encode(text)
            for _ in range(5):
                start = time.perf_counter_ns()
                ids = encode(text)
                elapsed = time.perf_counter_ns()-start
                samples[key].append(elapsed)
                assert len(ids)==count
                del ids
    medians = {k:round(statistics.median(v)/1e6,3) for k,v in samples.items()}
    print(name,count,medians,flush=True)
    report["results"][name] = dict(bytes=path.stat().st_size, tokens=count,
        sha256=hashlib.sha256(path.read_bytes()).hexdigest(), median_ms=medians, samples_ns=samples)
Path("results/results.json").write_text(json.dumps(report,indent=2)+"\n")

