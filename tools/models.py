"""Build native pair tables and equivalent HF tokenizers from tiktoken ranks."""
import struct
from pathlib import Path
import regex
import tiktoken
from tokenizers import Tokenizer, models, Regex, pre_tokenizers

root = Path("data")
root.mkdir(exist_ok=True)
chars = "".join(map(chr, range(0x110000)))
classes = bytearray(len(chars))
for code, pattern in enumerate([r"\p{Lu}|\p{Lt}", r"\p{Ll}", r"\p{Lm}|\p{Lo}", r"\p{M}", r"\p{N}", r"\s"], 1):
    for m in regex.finditer("(?:"+pattern+")+", chars):
        classes[m.start():m.end()] = bytes([code]) * len(m[0])

def build(name):
    enc = tiktoken.get_encoding(name)
    ranks = enc._mergeable_ranks
    alphabet = [None]*256
    for b in range(256):
        i = ranks[bytes([b])]
        alphabet[b] = chr(b if i<188 else 256+i-188)
    vocab = {''.join(alphabet[b] for b in token):rank for token,rank in ranks.items()}
    strings = {v:k for k,v in vocab.items()}
    pairs = []
    dense = bytearray(65536*4)
    slots = 1048576
    table = bytearray(slots*12)
    for token, rank in sorted(ranks.items(),key=lambda item:item[1]):
        for i in range(1,len(token)):
            a,b = ranks.get(token[:i]),ranks.get(token[i:])
            if a is None or b is None or max(a,b)>=rank:
                continue
            pairs.append((strings[a],strings[b]))
            if a<256 and b<256:
                struct.pack_into("<I",dense,4*(a*256+b),rank)
                continue
            pos = (a*65537+b*257+a*b*31)%slots
            while any(table[pos*12+8:pos*12+12]):
                pos = (pos+1)%slots
            struct.pack_into("<III",table,pos*12,a,b,rank)
    (root/(name+".bin")).write_bytes(classes+bytes(ranks[bytes([b])] for b in range(256))+dense+table)
    hf = Tokenizer(models.BPE(vocab,pairs,ignore_merges=True))
    hf.pre_tokenizer = pre_tokenizers.Sequence([
        pre_tokenizers.Split(Regex(enc._pat_str.replace("{1,3}+", "{1,3}")),behavior="isolated"),
        pre_tokenizers.ByteLevel(add_prefix_space=False,use_regex=False)])
    hf.save(str(root/(name+".json")),pretty=False)
    print(name,len(pairs),flush=True)

for name in ("cl100k_base","o200k_base"):
    build(name)

