"""Assess same-premises voltage proxy with chronological holdout; no source data changed."""
import argparse
from pathlib import Path
import pandas as pd
import numpy as np

def load_channel(path, is_held, flags):
    d=pd.read_csv(path,usecols=['timestamp','Vrms','real_power'])
    t=pd.to_datetime(d.timestamp,format='%d/%m/%Y %H:%M:%S',errors='coerce')
    ix=t.isna()
    if ix.any(): t.loc[ix]=pd.to_datetime(d.timestamp.loc[ix],format='%d-%b-%Y %H:%M:%S.%f',errors='raise')
    v=pd.to_numeric(d.Vrms,errors='coerce');p=pd.to_numeric(d.real_power,errors='coerce')
    # A diagnostic plausibility screen, not confirmation of physical validity.
    good=v.between(180,260)&np.isfinite(v)
    nominal=(v.eq(230).mean()>=.99)
    if nominal:good &= False
    if 'voltage_duplicates_power' in flags:good &= v.ne(p)
    a=pd.DataFrame({'time':t,'voltage':v.where(good),'power':p}).drop_duplicates('time').set_index('time').sort_index()
    return a

def metrics(obs, pred, name):
    e=pred-obs
    return {name+'_mae_v':float(np.abs(e).mean()),name+'_rmse_v':float(np.sqrt(np.mean(e**2))),name+'_bias_v':float(e.mean()),name+'_p95_abs_error_v':float(np.quantile(np.abs(e),.95))}

def main(root,manifest,out,entries=None):
    u=pd.read_csv(manifest);out.mkdir(parents=True,exist_ok=True)
    records=[]; power_rows=[]
    for entry,g in u[u.component=='WPILGT'].groupby('entry'):
        if entries and entry not in entries:continue
        channels={}
        for r in g.itertuples():channels[r.filename]=load_channel(root/r.data_path,r.voltage_use=='hold',r.flags)
        for r in g.itertuples():
            target=channels[r.filename]; held=r.voltage_use=='hold'
            # Only non-held, valid concurrent donors within the same published premises.
            donor_names=[x.filename for x in g.itertuples() if x.filename!=r.filename and x.voltage_use!='hold' and channels[x.filename].voltage.notna().any()]
            donor_frame=pd.concat([channels[n].voltage.rename(n) for n in donor_names],axis=1) if donor_names else pd.DataFrame()
            donor=donor_frame.median(axis=1).reindex(target.index) if donor_names else pd.Series(np.nan,index=target.index)
            valid=target.voltage.notna();over=valid&donor.notna();bad=~valid
            rec={'entry':entry,'file':r.filename,'held':held,'flags':r.flags,'rows':len(target),'plausible_target_rows':int(valid.sum()),'donor_count':len(donor_names),'target_overlap_rows':int(over.sum()),'invalid_voltage_rows':int(bad.sum()),'invalid_rows_with_donor':int((bad&donor.notna()).sum()),'all_rows_with_donor':int(donor.notna().sum()),'measured_v_p05':float(target.voltage.quantile(.05)) if valid.any() else None,'measured_v_p95':float(target.voltage.quantile(.95)) if valid.any() else None}
            # Entire first 70% of elapsed observation span is training; final 30% is test.
            split=target.index.min()+(target.index.max()-target.index.min())*.7
            tr=over&(target.index<split);te=over&(target.index>=split)
            # 1-minute sampling is not needed for totals; metrics on all aligned valid observations.
            rec.update(train_rows=int(tr.sum()),test_rows=int(te.sum()),training_days=int(target.index[tr].normalize().nunique()),test_days=int(target.index[te].normalize().nunique()))
            if tr.sum()>=100 and te.sum()>=100:
                y=target.voltage[te]; x=donor[te]
                const=float(target.voltage[tr].median());bias=float((target.voltage[tr]-donor[tr]).median())
                rec.update(training_median_v=const,training_median_offset_v=bias,**metrics(y,const,'constant'),**metrics(y,x,'donor'),**metrics(y,x+bias,'bias_corrected'),test_pearson=float(y.corr(x)))
            records.append(rec)
        mains=channels.get('Mains.csv')
        for r in g.itertuples():
            if r.role!='appliance':continue
            d=channels[r.filename]
            pr={'entry':entry,'file':r.filename,'held':r.active_power_use=='hold','finite_power_rows':int(np.isfinite(d.power).sum()),'power_p01':d.power.quantile(.01),'power_median':d.power.median(),'power_p99':d.power.quantile(.99),'power_max':d.power.max(),'zero_power_rows':int(d.power.eq(0).sum())}
            if mains is not None:
                p=mains.power.reindex(d.index);match=p.notna()&d.power.notna()
                pr.update(matched_mains_rows=int(match.sum()),appliance_gt_mains_rows=int((match&(d.power>p+50)).sum()),mains_held=bool(g.loc[g.filename=='Mains.csv','active_power_use'].iloc[0]=='hold'))
            power_rows.append(pr)
        print(entry,'done',flush=True)
    pd.DataFrame(records).to_csv(out/'voltage_proxy_validation.csv',index=False)
    pd.DataFrame(power_rows).to_csv(out/'power_plausibility.csv',index=False)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('root',type=Path);p.add_argument('--manifest',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--entry',action='append');a=p.parse_args();main(a.root,a.manifest,a.output,a.entry)
