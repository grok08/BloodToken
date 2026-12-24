"""Follow-up balanced paired blocks for unchanged cl100k_base controls."""
from multilingual import measure
from statistics import median
from pathlib import Path
import json
report={}
for name in ['latin','asian','mixed']:
    runs={'before':[],'after':[]}
    for i in range(6):
        for key in (['before','after'] if i%2==0 else ['after','before']):
            exe='data/before' if key=='before' else './bloodtoken'
            runs[key].append(measure([exe,'data/'+name+'.txt','5','cl100k_base']))
    report[name]=runs
    print(name, [median([ns for r in blocks for ns in r['samples_ns']])/1e6 for blocks in runs.values()], flush=True)
Path('results/controls.json').write_text(json.dumps(report,indent=2)+chr(10))
