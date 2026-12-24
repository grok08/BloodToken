"""Exercise every shortcut with varied neighbors and force cache collisions."""
from pathlib import Path
from random import Random
from subprocess import check_output
import tiktoken

table=Path("data/initial.bin").read_bytes()
chars=[chr(i) for i in range(65536) if any(table[68*i:68*i+4])]
rng=Random(786)
path=Path("data/contexts.txt")
enc=tiktoken.get_encoding("o200k_base")
for n in range(4):
    rng.shuffle(chars)
    text="".join(chars)+" ".join(chars[:1200])*3+"𠀀🌍\n"
    path.write_text(text)
    expected=enc.encode_ordinary(text)
    for exe in ['data/before','./bloodtoken']:
        actual=list(map(int,check_output([exe,path,"0","o200k_base"]).split()))
        if actual!=expected:
            raise ValueError((exe,n,len(expected),len(actual)))
    print(n,len(chars),len(expected),"matched")
