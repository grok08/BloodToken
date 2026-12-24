import subprocess,sys,tiktoken
from tokenizers import Tokenizer
from pathlib import Path
from verify import compare
name,path=sys.argv[1:]
enc=tiktoken.get_encoding(name)
assert compare(name,Path(path),enc,Tokenizer.from_file('data/'+name+'.json')) or False
expected=enc.encode_ordinary(Path(path).read_bytes().decode())
assert list(map(int,subprocess.check_output(['data/before',path,'0',name]).split()))==expected
print(len(expected))
