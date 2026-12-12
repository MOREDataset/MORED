"""Optional exploratory voltage estimates, separate from measured core. No recalculation of power."""
import argparse, hashlib
from pathlib import Path
import pandas as pd
import numpy as np
from assess_voltage_proxy import load_channel
from prepare_curated import digest, canonical_timestamp

TARGETS={
'WPILGT/Premises 1/Washing_machine.csv':'uncalibrated_peer_proxy',
'WPILGT/Premises 3/Mains.csv':'uncalibrated_peer_proxy',
'WPILGT/Premises 3/Refrigerator.csv':'validated_offset_peer',
'WPILGT/Premises 4/Mains.csv':'uncalibrated_peer_proxy',
'WPILGT/Premises 7/Refrigerator.csv':'uncalibrated_peer_proxy',
'WPILGT/Premises 8/TV.csv':'uncalibrated_peer_proxy',
'WPILGT/Premises 10/Refrigerator.csv':'uncalibrated_peer_proxy',
'WP/Premises 7/APT7.csv':'validated_short_gap',
'WP/Premises 9/APT9.csv':'validated_short_gap',
}

def interpolate_short(s, seconds, step, bad):
    v=s.to_numpy(dtype=float);valid=np.isfinite(v)&(v>=180)&(v<=260)
    starts=np.flatnonzero(bad&~np.r_[False,bad[:-1]])
    ends=np.flatnonzero(bad&~np.r_[bad[1:],False])
    out=np.full(len(v),np.nan)
    for a,b in zip(starts,ends):
        if a>0 and b<len(v)-1 and valid[a-1] and valid[b+1] and seconds[b+1]-seconds[a-1]==(b-a+2)*step and seconds[b+1]-seconds[a-1]<=120:
            out[a:b+1]=np.interp(seconds[a:b+1],seconds[[a-1,b+1]],v[[a-1,b+1]])
    return out

def main(root,manifest,validation,out):
    u=pd.read_csv(manifest);val=pd.read_csv(validation)
    out.mkdir(parents=True,exist_ok=False);rows=[]
    for path,method in TARGETS.items():
        m=u[u.data_path==path].iloc[0];src=root/path
        if digest(src,'md5')!=m.source_md5:raise ValueError(path+' checksum mismatch')
        d=pd.read_csv(src,dtype=str,keep_default_na=False)
        stamps=canonical_timestamp(d.timestamp);t=pd.DatetimeIndex(pd.to_datetime(stamps));v=pd.to_numeric(d.Vrms,errors='coerce')
        count=np.zeros(len(d),dtype=int)
        if method=='validated_short_gap':
            bad=(~np.isfinite(v)|(v<0)) if m.filename=='APT9.csv' else ~v.between(180,260)
            est=interpolate_short(v,t.asi8//10**9,int(m.observed_step_seconds),bad.to_numpy())
        else:
            peers=[]
            for b in u[(u.component==m.component)&(u.entry==m.entry)&(u.filename!=m.filename)&(u.voltage_use!='hold')].itertuples():
                p=root/b.data_path
                if digest(p,'md5')!=b.source_md5:raise ValueError(str(p)+' checksum mismatch')
                peers.append(load_channel(p,False,b.flags).voltage.rename(b.filename))
            a=pd.concat(peers,axis=1).reindex(t)
            count=a.notna().sum(axis=1).to_numpy()
            est=a.median(axis=1).to_numpy()
            if method=='validated_offset_peer':
                q=val[(val.entry==m.entry)&(val.file==m.filename)].iloc[0]
                est+=float(q.training_median_offset_v)
                est[v.between(180,260).to_numpy()]=np.nan
        finite=np.isfinite(est)
        # Retain source voltage and power unchanged. An estimate is not an observed voltage.
        result=pd.DataFrame({'timestamp':stamps,'source_Vrms':d.Vrms,'reported_power':d.real_power,
                             'estimated_Vrms':pd.Series(est).round(3),'estimate_method':np.where(finite,method,'none'),
                             'concurrent_donor_count':np.where(finite,count,0)})
        # APT9 is a sparse overlay; all held channels retain full original rows.
        if m.filename=='APT9.csv':result=result.loc[finite]
        target=out/path;target.parent.mkdir(parents=True,exist_ok=True);result.to_csv(target,index=False)
        rows.append(dict(data_path=path,source_md5=m.source_md5,source_rows=len(d),output_rows=len(result),estimated_rows=int(finite.sum()),method=method,power_status='as_reported_unverified_for_held_channels' if m.filename!='APT9.csv' else 'unchanged_source_power',output_sha256=digest(target,'sha256')))
        print(path,int(finite.sum()),len(result),flush=True)
    pd.DataFrame(rows).to_csv(out/'extension_manifest.csv',index=False)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('root',type=Path);p.add_argument('--manifest',type=Path,required=True);p.add_argument('--validation',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();main(a.root,a.manifest,a.validation,a.output)
