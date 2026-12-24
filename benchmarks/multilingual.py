"""Run in Linux after models.py, corpus.py, build.sh and verify.py."""
import sys
from time import perf_counter_ns

def worker(name, path, impl, runs):
    if impl == 'hf':
        from tokenizers import Tokenizer
        hf = Tokenizer.from_file(f"data/{name}.json")
        encode = lambda s: hf.encode(s).ids
    else:
        import tiktoken
        enc = tiktoken.get_encoding(name)
        encode = enc.encode_ordinary if impl == 'list' else lambda s: memoryview(
            enc._core_bpe.encode_to_tiktoken_buffer(s,set())).cast("B").cast("I")
    with open(path, 'rb') as source:
        text = source.read().decode()
    count = len(encode(text))
    for _ in range(int(runs)):
        start = perf_counter_ns()
        ids = encode(text)
        elapsed = perf_counter_ns()-start
        assert len(ids)==count
        del ids
        print(elapsed)

if __name__ == "__main__" and len(sys.argv)>1:
    worker(*sys.argv[1:])
    sys.exit()

import hashlib
import json
import os
import random
import statistics
import tempfile
from pathlib import Path

def measure(cmd):
    with tempfile.TemporaryFile() as out:
        pid = os.posix_spawn(cmd[0],cmd,os.environ,
            file_actions=[(os.POSIX_SPAWN_DUP2,out.fileno(),1)])
        _, status, usage = os.wait4(pid,0)
        if status:
            raise RuntimeError((cmd,status))
        out.seek(0)
        ns = list(map(int,out))
    assert len(ns)==5
    return dict(median_ms=round(statistics.median(ns)/1e6,3),
                peak_rss_mib=round(usage.ru_maxrss/1024,2), samples_ns=ns)

if __name__ == "__main__":
    rng = random.Random(73)
    results = {}
    for name in ['cl100k_base','o200k_base']:
        for group in ['latin','asian','mixed']:
            path = f'data/{group}.txt'
            row = results[name+'/'+group] = dict(bytes=os.stat(path).st_size,
                sha256=hashlib.sha256(Path(path).read_bytes()).hexdigest())
            keys = ['blood','list','buffer','hf']
            rng.shuffle(keys)
            for impl in keys:
                cmd = (['./bloodtoken',path,'5',name] if impl=='blood' else
                       [sys.executable,__file__,name,path,impl,'5'])
                row[impl] = measure(cmd)
                print(name,group,impl,row[impl],flush=True)
            Path('results/multilingual.json').write_text(json.dumps(results,indent=2)+chr(10))
