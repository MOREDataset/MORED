"""Validate the extension against original values, timestamps and expected estimate counts."""
import argparse
from pathlib import Path
import pandas as pd
import numpy as np
from prepare_curated import canonical_timestamp,digest

def main(root,extension,proxy_path,gaps_path):
    m=pd.read_csv(extension/'extension_manifest.csv');proxy=pd.read_csv(proxy_path);gaps=pd.read_csv(gaps_path)
    records=[]
    for r in m.itertuples():
        raw=root/r.data_path;p=extension/r.data_path
        if digest(raw,'md5')!=r.source_md5 or digest(p,'sha256')!=r.output_sha256:raise ValueError(r.data_path)
        d=pd.read_csv(raw,dtype=str,keep_default_na=False);s=pd.read_csv(p,dtype=str,keep_default_na=False)
        d['timestamp']=canonical_timestamp(d.timestamp)
        if r.data_path.endswith('APT9.csv'):d=d.set_index('timestamp').loc[s.timestamp].reset_index()
        if not s.timestamp.equals(d.timestamp.reset_index(drop=True)) or not s.source_Vrms.equals(d.Vrms.reset_index(drop=True)) or not s.reported_power.equals(d.real_power.reset_index(drop=True)):raise ValueError('source mismatch '+r.data_path)
        v=pd.to_numeric(s.estimated_Vrms,errors='coerce');finite=np.isfinite(v)
        if finite.sum()!=r.estimated_rows or len(s)!=r.output_rows:raise ValueError('counts '+r.data_path)
        if not (s.estimate_method[finite]==r.method).all() or not (s.estimate_method[~finite]=='none').all():raise ValueError('method '+r.data_path)
        count=pd.to_numeric(s.concurrent_donor_count,errors='raise')
        if r.method=='validated_short_gap':
            expected=int(gaps.loc[gaps.file==Path(r.data_path).name,'bounded_short_gap_rows'].iloc[0])
            if (count!=0).any():raise ValueError('short gap donors')
        else:
            entry=Path(r.data_path).parent.name;filename=Path(r.data_path).name
            q=proxy[(proxy.entry==entry)&(proxy.file==filename)].iloc[0]
            expected=int(q.invalid_rows_with_donor if r.method=='validated_offset_peer' else q.all_rows_with_donor)
            if (count[finite]<1).any():raise ValueError('missing donors')
        if int(finite.sum())!=expected:raise ValueError(f'estimate count mismatch {r.data_path}: {finite.sum()} != {expected}')
        records.append(dict(data_path=r.data_path,verified_rows=len(s),verified_estimates=int(finite.sum()),estimated_min_v=float(v.min()),estimated_max_v=float(v.max()),estimated_outside_180_260=int((finite&~v.between(180,260)).sum()),source_columns_unchanged=True))
        print(r.data_path,'verified',int(finite.sum()),flush=True)
    pd.DataFrame(records).to_csv(extension/'validation.csv',index=False)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('root',type=Path);p.add_argument('extension',type=Path);p.add_argument('--proxy',type=Path,required=True);p.add_argument('--gaps',type=Path,required=True);a=p.parse_args();main(a.root,a.extension,a.proxy,a.gaps)
