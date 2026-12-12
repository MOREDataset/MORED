"""Validate bounded interpolation by artificial gaps on the three flagged WP channels."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
def main(root,out):
 records=[]
 for n in (6,7,9):
  p=root/f'WP/Premises {n}/APT{n}.csv'
  d=pd.read_csv(p);t=pd.to_datetime(d.timestamp,format='%d/%m/%Y %H:%M:%S')
  v=pd.to_numeric(d.Vrms,errors='coerce').to_numpy();sec=t.astype('int64').to_numpy()//10**9
  step=int(pd.Series(np.diff(sec)).mode().iloc[0]);valid=np.isfinite(v)&(v>=180)&(v<=260)
  # Only missing/nonfinite/negative values for non-held channels; APT7 additionally
  # screens all implausible voltage to evaluate potential restoration (not release).
  bad=(~np.isfinite(v)|(v<0)) if n!=7 else ~valid
  starts=np.flatnonzero(bad & ~np.r_[False,bad[:-1]])
  ends=np.flatnonzero(bad & ~np.r_[bad[1:],False])
  rec={'file':f'APT{n}.csv','rows':len(d),'candidate_missing_or_bad_rows':int(bad.sum()),'candidate_gap_runs':len(starts),'modal_interval_sec':step}
  eligible=[]
  for a,b in zip(starts,ends):
   if a>0 and b<len(v)-1 and valid[a-1] and valid[b+1] and sec[b+1]-sec[a-1]==(b-a+2)*step and (sec[b+1]-sec[a-1])<=120:
    eligible.append((a,b))
  rec.update(bounded_short_gap_runs=len(eligible),bounded_short_gap_rows=sum(b-a+1 for a,b in eligible),largest_gap_rows=int(max(ends-starts+1,default=0)))
  # Use deterministic artificial blocks sampled from valid, regularly spaced test period.
  # Fit median baseline on first 70%; test final 30%. Sample up to 5000 gaps of each actual eligible length.
  split=int(len(v)*.7);train=v[:split][valid[:split]];baseline=np.median(train);rng=np.random.default_rng(42)
  errors=[];base_errors=[]
  lengths=sorted(set(b-a+1 for a,b in eligible))
  for length in lengths:
   if split+length+1>=len(v):continue
   count=np.cumsum(np.r_[0,(~valid).astype(np.int64)])
   starts2=np.arange(split,len(v)-length-1)
   valid2=(count[starts2+length+2]-count[starts2])==0
   regular=(sec[starts2+length+1]-sec[starts2])==(length+1)*step
   a=starts2[valid2&regular]
   if not len(a):continue
   a=rng.choice(a,min(len(a),5000),replace=False)
   offsets=np.arange(1,length+1)
   actual=v[a[:,None]+offsets]
   pred=v[a,None]+(v[a+length+1]-v[a])[:,None]*offsets/(length+1)
   errors.extend((pred-actual).ravel());base_errors.extend((baseline-actual).ravel())
  rec.update(test_masked_rows=len(errors))
  if errors:
   e=np.asarray(errors);b=np.asarray(base_errors)
   rec.update(interpolation_mae_v=float(abs(e).mean()),interpolation_p95_abs_v=float(np.quantile(abs(e),.95)),constant_mae_v=float(abs(b).mean()))
  records.append(rec)
 pd.DataFrame(records).to_csv(out,index=False)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('root',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args();main(a.root,a.output)
