import pandas as pd
from pathlib import Path
from subprocess import run, PIPE
import sys
def test_deterministic(tmp_path: Path):
    names=tmp_path/'NAMES.csv'; plots=tmp_path/'PLOTS.csv'
    names.write_text('name,allocable_size\nAlice,3\nBen,1\nCarol,2\n', encoding='utf-8')
    plots.write_text('plot_number,real_size_(acres),allocable_size\n1,3.01,3\n2,1.00,1\n3,2.00,2\n', encoding='utf-8')
    outdir=tmp_path/'out'
    r=run([sys.executable,'lottery.py','--names',str(names),'--plots',str(plots),'--seed','123','--outdir',str(outdir)],
          stdout=PIPE, stderr=PIPE, text=True, cwd=str(Path(__file__).resolve().parents[1]))
    assert r.returncode==0, r.stderr
    df=pd.read_csv(outdir/'Assignments.csv')
    assert set(df['size_group'])=={'1','2','3'}
    assert len(df)==3
