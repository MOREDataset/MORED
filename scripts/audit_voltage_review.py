"""Targeted voltage/power agreement review of high-risk channels identified in file_qa.csv."""
import argparse
from pathlib import Path
import pandas as pd
import numpy as np
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('root',type=Path);p.add_argument('qa_dir',type=Path);a=p.parse_args()
    f=pd.read_csv(a.qa_dir/'file_qa.csv')
    x=f[(f.status=='csv_profiled')&(f.filename!='Events.csv')].copy()
    x=x[(x.Vrms_zero>x.rows*.1)|(x.Vrms_positive_outside_180_260>x.rows*.1)|(x.Vrms_negative>0)|(x.Vrms_missing_or_nonfinite>0)]
    out=[]
    for r in x.itertuples():
        d=pd.read_csv(a.root/r.component/r.entry/r.filename)
        valid=np.isfinite(d.Vrms)&np.isfinite(d.real_power)
        eq=(d.Vrms==d.real_power)&valid
        out.append(dict(component=r.component,entry=r.entry,filename=r.filename,rows=len(d),finite_pairs=int(valid.sum()),voltage_equals_power_rows=int(eq.sum()),voltage_equals_power_pct=round(100*eq.sum()/len(d),5)))
    pd.DataFrame(out).to_csv(a.qa_dir/'voltage_review.csv',index=False)
if __name__=='__main__':main()
