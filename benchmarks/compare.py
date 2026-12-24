"""Linux comparison driver. Reuse the original isolated workers and wait4 measurement."""
import sys, random, statistics, json, hashlib, subprocess
from pathlib import Path
from multilingual import measure

def worker(name, path, impl):
    if impl in ('before','after'):
        return measure(['data/before' if impl=='before' else './bloodtoken',path,'5',name])
    return measure([sys.executable,'benchmarks/multilingual.py',name,path,impl,'5'])

cases={'o200k_base':['asian.txt','mixed.txt','east-dev.txt','mixed-dev.txt','latin.txt'],
       'cl100k_base':['latin.txt','asian.txt','mixed.txt'],
       'gpt2':['http.txt','parser.ts','ja.txt']}
rng=random.Random(125)
report={}
for name,files in cases.items():
    for file in files:
        path='data/'+file
        count=int(subprocess.check_output([sys.executable,'tests/parity.py',name,path]).split()[-1])
        row=dict(bytes=Path(path).stat().st_size,sha256=hashlib.sha256(Path(path).read_bytes()).hexdigest(),tokens=count)
        runs={key:[] for key in ['before','after','list','buffer','hf']}
        for i in range(3 if name!='cl100k_base' else 1):
            order=list(runs) if i==0 or name=='gpt2' else ['before','after','buffer']
            rng.shuffle(order)
            for key in order:
                runs[key].append(worker(name,path,key))
        for key,values in runs.items():
            samples=[n for run in values for n in run['samples_ns']]
            row[key]=dict(median_ms=round(statistics.median(samples)/1e6,3),
                          peak_rss_mib=max(v['peak_rss_mib'] for v in values),rounds=values)
        report[name+'/'+file]=row
        print(name,file,count,[(k,row[k]['median_ms'],row[k]['peak_rss_mib']) for k in runs],flush=True)
        Path('results/comparison.json').write_text(json.dumps(report,indent=2)+chr(10))
