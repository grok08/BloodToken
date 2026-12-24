from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import requests

root = Path("data")
root.mkdir(exist_ok=True)
sources = {"latin": ["English-EWT en_ewt", "Spanish-AnCora es_ancora"],
           "asian": ["Japanese-GSD ja_gsd", "Chinese-GSD zh_gsd", "Korean-GSD ko_gsd"],
           "mixed": ["Hindi-HDTB hi_hdtb", "Arabic-PADT ar_padt", "Russian-SynTagRus ru_syntagrus-a"]}

def download(spec):
    repo, code = spec.split()
    code, _, part = code.partition("-")
    name = f"{code}-ud-train{('-'+part) if part else ''}.conllu"
    path = root/name
    url = f"https://raw.githubusercontent.com/UniversalDependencies/UD_{repo}/r2.15/{name}"
    if not path.exists():
        r = requests.get(url,timeout=120)
        r.raise_for_status()
        path.write_bytes(r.content)
    text = "".join(line[9:] for line in path.open() if line.startswith("# text = "))
    assert len(text)>10000
    print(repo,len(text.encode()),flush=True)
    return text

with ThreadPoolExecutor(3) as pool:
    for group, specs in sources.items():
        texts = list(pool.map(download,specs))
        (root/(group+".txt")).write_text("".join(t.encode()[:1200000].decode(errors="ignore").rsplit("\n",1)[0]+"\n" for t in texts))

