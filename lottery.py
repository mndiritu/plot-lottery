#!/usr/bin/env python3
import argparse, random, re, json
from pathlib import Path
import pandas as pd

def normalize_cols(cols): return [c.strip().lower().replace(' ','_') for c in cols]
def normalize_size(v):
    if pd.isna(v): return None
    import re as _r
    s=str(v).strip().lower()
    m=_r.search(r'(\d+(?:\.\d+)?)', s)
    return m.group(1) if m else s
def plot_sort_key(v):
    s=str(v)
    try: return (0, float(s))
    except: return (1, s)

def main():
    ap=argparse.ArgumentParser(description='Transparent plot lottery (audit-ready)')
    ap.add_argument('--names', required=True)
    ap.add_argument('--plots', required=True)
    ap.add_argument('--seed', type=int, default=None)
    ap.add_argument('--outdir', default='out')
    args=ap.parse_args()

    out=Path(args.outdir); out.mkdir(parents=True, exist_ok=True)
    names=pd.read_csv(args.names); plots=pd.read_csv(args.plots)
    names.columns=normalize_cols(names.columns); plots.columns=normalize_cols(plots.columns)

    name_col=next((c for c in names.columns if c in ('name','names','member','allottee','allottees')), names.columns[0])
    alloc_col=next((c for c in names.columns if ('allocable' in c and 'size' in c) or c in ('size','plot_size','acreage')), names.columns[1] if len(names.columns)>1 else names.columns[0])

    plotnum_col=next((c for c in plots.columns if 'plot' in c and ('no' in c or 'number' in c or 'id' in c)), plots.columns[0])
    plot_alloc_col=next((c for c in plots.columns if ('allocable' in c and 'size' in c) or c in ('allocable','size')), plots.columns[1] if len(plots.columns)>1 else plots.columns[0])
    plot_true_col=next((c for c in plots.columns if ('real' in c or 'true' in c) and 'size' in c), None)

    names['_alloc_norm']=names[alloc_col].apply(normalize_size)
    plots['_alloc_norm']=plots[plot_alloc_col].apply(normalize_size)

    rng=random.Random(args.seed)
    groups=sorted([x for x in names['_alloc_norm'].dropna().unique()], key=lambda z: float(z))
    assignments=[]; warnings=[]

    for g in groups:
        ppl=names[names['_alloc_norm']==g].copy()
        ppl['_rand']=[rng.random() for _ in range(len(ppl))]
        ppl=ppl.sort_values('_rand').reset_index(drop=True)

        pls=plots[plots['_alloc_norm']==g].copy()
        pls=pls.sort_values(by=plotnum_col, key=lambda c: c.map(plot_sort_key)).reset_index(drop=True)

        n=min(len(ppl), len(pls))
        if len(pls)<len(ppl): warnings.append(f'Size {g}: {len(ppl)-len(pls)} unassigned person(s).')
        if len(pls)>len(ppl): warnings.append(f'Size {g}: {len(pls)-len(ppl)} unassigned plot(s).')
        for i in range(n):
            pr=ppl.iloc[i]; pl=pls.iloc[i]
            assignments.append({
                'size_group': g, 'allocation_order': i+1,
                'name': pr[name_col], 'allocable_size_member': pr[alloc_col],
                'random_number': pr['_rand'], 'plot_number': pl[plotnum_col],
                'plot_real_size': (pl[plot_true_col] if plot_true_col else None),
                'plot_allocable_size': pl[plot_alloc_col],
            })

    pd.DataFrame(assignments).to_csv(out/'Assignments.csv', index=False)
    pc=names['_alloc_norm'].value_counts().to_dict(); qc=plots['_alloc_norm'].value_counts().to_dict()
    rows=[]
    for k in sorted(set(pc)|set(qc), key=lambda x: float(x)):
        rows.append({'size_group': k, 'people_count': int(pc.get(k,0)), 'plot_count': int(qc.get(k,0)), 'surplus_plots': int(qc.get(k,0))-int(pc.get(k,0))})
    pd.DataFrame(rows).to_csv(out/'Counts_Summary.csv', index=False)

    report={'seed': args.seed, 'inputs': {'names': Path(args.names).name, 'plots': Path(args.plots).name},
            'warnings': warnings}
    (out/'Audit_Report.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    print('OK')

if __name__=='__main__': main()
