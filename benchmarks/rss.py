"""Cross-check small-process peak memory using a lightweight GNU time parent."""
import json, subprocess
from pathlib import Path
results={}
for case in json.loads(Path('results/comparison.json').read_text()):
    model,name=case.split('/')
    results[case]={}
    for key,exe in [('before','data/before'),('after','./bloodtoken')]:
        proc=subprocess.run(['/usr/bin/time','-f','%M',exe,'data/'+name,'5',model],
                            stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,check=True)
        results[case][key]=round(int(proc.stderr)/1024,2)
    print(case,results[case],flush=True)
Path('results/native_rss.json').write_text(json.dumps(results,indent=2)+chr(10))
