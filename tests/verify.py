import subprocess
from pathlib import Path
import tiktoken
from tokenizers import Tokenizer
from itertools import zip_longest
import random

def compare(name, path, enc, hf):
    text = path.read_bytes().decode()
    ids = enc.encode_ordinary(text)
    for key in ['blood','hf','buffer']:
        if key=='blood':
            result = subprocess.check_output(['./bloodtoken',path,'0',name])
            got = list(map(int,result.splitlines()))
        elif key=='buffer':
            got = list(memoryview(enc._core_bpe.encode_to_tiktoken_buffer(text,set())).cast("B").cast("I"))
        else:
            got = hf.encode(text).ids
        if got != ids:
            i = next(i for i,(x,y) in enumerate(zip_longest(ids,got)) if x!=y)
            print(name,path,key,i,repr(enc.decode(ids[max(0,i-10):i+10])),ids[i:i+6],got[i:i+6],flush=True)
            return False
    print(name,path,len(ids),'matched',flush=True)
    return True

if __name__=='__main__':
    ok = True
    for name in ['cl100k_base','o200k_base']:
        enc = tiktoken.get_encoding(name)
        hf = Tokenizer.from_file(f'data/{name}.json')
        path=Path('data/check.txt')
        for sample in ['', "I'm WE'RE they've 0000012\r\n\n 🙃中文 عَرَبِي 日本語 नमस्ते <|endoftext|>", ''.join(random.Random(12).choices("éĒ\u0301'aAZ1\t\n\r   /!漢한ا০शि😃",k=30000))]:
            path.write_text(sample)
            ok &= compare(name,path,enc,hf)
        for group in ['latin','asian','mixed']:
            ok &= compare(name,Path(f'data/{group}.txt'),enc,hf)
    assert ok

