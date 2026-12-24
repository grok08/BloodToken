from pathlib import Path
import requests
from concurrent.futures import ThreadPoolExecutor
from tokenizers import Tokenizer, models, pre_tokenizers
import json

root=Path('data')
def download(spec):
    repo,code=spec.split()
    name=f'{code}-ud-dev.conllu'
    path=root/name
    if not path.exists():
        r=requests.get(f'https://raw.githubusercontent.com/UniversalDependencies/UD_{repo}/r2.15/{name}',timeout=90)
        r.raise_for_status()
        path.write_bytes(r.content)
    return ''.join(line[9:] for line in path.open() if line.startswith('# text = '))

with ThreadPoolExecutor(3) as pool:
    for group,specs in [('east-dev',['Japanese-GSD ja_gsd','Chinese-GSD zh_gsd','Korean-GSD ko_gsd']),
                        ('mixed-dev',['Hindi-HDTB hi_hdtb','Arabic-PADT ar_padt','Russian-SynTagRus ru_syntagrus'])]:
        text=''.join(pool.map(download,specs))
        print(group,len(text.encode()),flush=True)
        (root/(group+'.txt')).write_text(text)

hf=Tokenizer(models.BPE(json.loads((root/'vocab.json').read_text()),
                         [tuple(p) for p in json.loads((root/'pairs.json').read_text())]))
hf.pre_tokenizer=pre_tokenizers.ByteLevel(add_prefix_space=False)
hf.save('data/gpt2.json',pretty=False)
