"""Format the complete comparison without selecting favorable samples."""
from pathlib import Path
import json

data=json.loads(Path('results/comparison.json').read_text())
assert len(data)==11
rss=json.loads(Path('results/native_rss.json').read_text())
lines=['# Before and after on the same machine','',
       'All five interfaces returned matching IDs on each row. '
       f'The comparison covers {sum(r["tokens"] for r in data.values()):,} IDs. '
       'See [method and limitations](OPTIMIZATION.md) and [all samples](../results/comparison.json).','']
for metric,title in [('median_ms','Median encoding time in ms'),('peak_rss_mib','Peak resident memory in MiB')]:
    lines.extend(['## '+title,'',
      '| Encoding / dataset | Before | After | Change | tiktoken buffer | tiktoken list | Hugging Face |',
      '|---|---:|---:|---:|---:|---:|---:|'])
    if metric=='peak_rss_mib':
        lines[-2:-2]=['BloodToken uses the separate [GNU time run](../results/native_rss.json) to avoid a 20.79 MiB launcher floor. Reference peaks use wait4. See the method notes.','']
    for name,row in data.items():
        a,b,c,d,e=[row[key][metric] for key in ['before','after','buffer','list','hf']]
        if metric=='peak_rss_mib':
            a,b=rss[name]['before'],rss[name]['after']
        lines.append(f'| {name} | {a:.2f} | {b:.2f} | {b/a-1:+.1%} | {c:.2f} | {d:.2f} | {e:.2f} |')
    lines.append('')
lines.extend(['## Stability of o200k_base results','',
              'Each entry reports the median time in ms for one block of five warm encodes.','',
              '| Dataset | Before | After | tiktoken buffer |','|---|---|---|---|'])
for name,row in data.items():
    if name.startswith('o200k'):
        vals=[', '.join(f"{b['median_ms']:.2f}" for b in row[key]['rounds']) for key in ['before','after','buffer']]
        lines.append('| '+name+' | '+' | '.join(vals)+' |')
Path('docs/COMPARISON.md').write_text(chr(10).join(lines)+chr(10))
