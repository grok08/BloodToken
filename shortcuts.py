"""Derive safe initial BPE symbols from the vocabulary alone."""
from pathlib import Path
from collections import defaultdict
import struct
import tiktoken

ranks=tiktoken.get_encoding("o200k_base")._mergeable_ranks
# A first interfering merge must contain a proper prefix or suffix of
# the scalar plus at least the adjacent byte. Keep the minimum possible
# rank for every such crossing, allowing even unreachable tokens.
left=defaultdict(dict)
right=defaultdict(dict)
for token,rank in sorted(ranks.items(),key=lambda x:x[1]):
    for i in range(1,min(len(token),3)):
        left[token[-i:]].setdefault(token[-i-1],rank)
        right[token[:i]].setdefault(token[i],rank)

table=bytearray(65536*68)
for token,rank in ranks.items():
    if len(token) not in (2,3):
        continue
    try:
        char=token.decode()
    except UnicodeDecodeError:
        continue
    if len(char)!=1:
        continue
    if len(token)==3 and min(ranks.get(token[:2],10**6),ranks.get(token[1:],10**6))>=rank:
        continue
    pos=ord(char)*68
    struct.pack_into("<I",table,pos,rank)
    for i in range(1,len(token)):
        for offset,neighbors in [(4,left[token[:i]]),(36,right[token[i:]])]:
            for b,cross in neighbors.items():
                if cross<=rank:
                    table[pos+offset+b//8] |= 1<<(b%8)
Path('data/initial.bin').write_bytes(table)
