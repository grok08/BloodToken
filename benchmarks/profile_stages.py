"""Build scan-only variants with observable piece boundaries, outside the source tree."""
import subprocess, tempfile, shutil, json, statistics
from pathlib import Path
root=Path.cwd()
report={}
for label, src, exe in [('before',Path('benchmarks/before'), 'data/before'), ('after',root/'src','./bloodtoken')]:
    with tempfile.TemporaryDirectory() as d:
        for f in [*src.glob('*.blood'),Path('build.sh')]:
            shutil.copy(f,d)
        p=Path(d)/'main.blood'
        s=p.read_text()
        s=s.replace("    if large { return fast(m,s,initial) }","")
        s=s[:s.index('        let base = ids.len()')]+'        ids.push(end)\n'+s[s.index('        start = end'):]
        p.write_text(s.replace('    let ranks = Vec.new<u64>()',''))
        subprocess.run(['bash','build.sh','.'],cwd=d,check=True)
        for group in ['asian','mixed']:
            stats={}
            for mode,bin in [('split',str(Path(d)/'bloodtoken')),('full',exe)]:
                ns=list(map(int,subprocess.check_output([bin,'data/'+group+'.txt','5','o200k_base']).split()))
                stats[mode]=statistics.median(ns)/1e6
            report[label+'/'+group]=stats
            print(label,group,stats,flush=True)
        Path('results/stages-rerun.json').write_text(json.dumps(report,indent=2))
    if Path('src/main.blood').read_bytes()==Path('benchmarks/before/main.blood').read_bytes(): break
