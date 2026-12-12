"""Apply confirmed overlap and emonPi nominal-voltage screening to prior manifest."""
import argparse
from pathlib import Path
import pandas as pd
def main(old,out):
    d=pd.read_csv(old)
    for path,flag in [('WP/Premises 10/APT10.csv','exact_contained_recording_in_APT12'),('WPILGT/Premises 1/Washing_machine.csv','nominal_230V_emonPi_possible_apparent_power')]:
        i=d.data_path.eq(path)
        if i.sum()!=1:raise ValueError(path)
        d.loc[i,'flags']=d.loc[i,'flags'].map(lambda x:flag if x=='none' else x+';'+flag)
        d.loc[i,['voltage_use','active_power_use']]='hold'
        if path.startswith('WPILGT'):d.loc[i,'nilm_pair_use']='hold_power_review'
    d['policy_version']='2026-12-12-v2'
    d.to_csv(out,index=False)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('old',type=Path);p.add_argument('out',type=Path);a=p.parse_args();main(a.old,a.out)
