"""Screen exact contemporaneous measurement duplication, then verify high matches on full records."""
import argparse, itertools
from pathlib import Path
import pandas as pd
import numpy as np

def load(p,sample=False):
    d=pd.read_csv(p,usecols=['timestamp','Vrms','real_power'])
    # sample on common five-minute boundaries (independent of row order)
    if sample:
        t=d.timestamp.astype(str)
        # both supported timestamp forms have HH:MM:SS starting at positions below.
        regular=t.str.contains('/',regex=False)
        hhmmss=t.str.slice(11,19).where(regular,t.str.slice(12,20))
        d=d[hhmmss.str.slice(3,5).str.endswith(('0','5')) & hhmmss.str.endswith(':00')].copy()
    t=pd.to_datetime(d.timestamp,format='%d/%m/%Y %H:%M:%S',errors='coerce')
    i=t.isna()
    if i.any():t.loc[i]=pd.to_datetime(d.timestamp.loc[i],format='%d-%b-%Y %H:%M:%S.%f',errors='raise')
    return d.assign(time=t).drop_duplicates('time').set_index('time')[['Vrms','real_power']]

def compare(a,b):
    x=a.join(b,how='inner',lsuffix='_a',rsuffix='_b')
    both=(x.Vrms_a.eq(x.Vrms_b)&x.real_power_a.eq(x.real_power_b))
    return len(x),int(both.sum()),int(x.Vrms_a[both].nunique()),int(x.real_power_a[both].nunique())

def main(root,manifest,out):
    u=pd.read_csv(manifest);paths=u.data_path.tolist()
    s={p:load(root/p,True) for p in paths}
    rows=[]
    for a,b in itertools.combinations(paths,2):
        if s[a].empty or s[b].empty or s[a].index.min()>s[b].index.max() or s[b].index.min()>s[a].index.max():continue
        n,k,nv,npow=compare(s[a],s[b])
        # Broad candidate rule: 100 matching sampled rows and >= 20% of aligned rows,
        # including exact file duplicates. Extremely short overlaps not ruled out.
        if n and k>=100 and k/n>=.2:
            aa=load(root/a);bb=load(root/b);nn,kk,nvv,npp=compare(aa,bb)
            rows.append(dict(path_a=a,path_b=b,sample_overlap=n,sample_equal=k,full_rows_a=len(aa),full_rows_b=len(bb),full_overlap=nn,full_equal=kk,full_equal_pct=round(100*kk/nn,6),distinct_matched_voltage=nvv,distinct_matched_power=npp))
            print(a,b,nn,kk,flush=True)
    pd.DataFrame(rows).to_csv(out,index=False)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('root',type=Path);p.add_argument('--manifest',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();main(a.root,a.manifest,a.output)
