"""Summarize file-level QA by published premises (not deduplicated households)."""
import argparse
from pathlib import Path
import pandas as pd
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('directory',type=Path);a=p.parse_args()
    f=pd.read_csv(a.directory/'file_qa.csv')
    for c in ['first_timestamp','last_timestamp']: f[c]=pd.to_datetime(f[c],errors='coerce')
    x=f[f.status=='csv_profiled']; rec=[]
    for (comp,entry),g in x.groupby(['component','entry']):
        data=g[g.filename!='Events.csv']; ev=g[g.filename=='Events.csv']
        mains=data[data.filename=='Mains.csv'] if comp=='WPILGT' else data
        rec.append(dict(component=comp,entry=entry,measurement_files=len(data),event_files=len(ev),
                        mains_files=len(mains),measurement_rows=int(data.rows.sum()),event_rows=int(ev.rows.sum()),
                        first_measurement_timestamp=data.first_timestamp.min(),last_measurement_timestamp=data.last_timestamp.max(),
                        observed_modes_seconds='|'.join(str(int(v)) for v in sorted(data.modal_step_seconds.dropna().unique())),
                        min_modal_grid_coverage_pct=data.modal_grid_coverage_pct.min(),
                        max_modal_grid_coverage_pct=data.modal_grid_coverage_pct.max(),
                        invalid_measurement_timestamps=int(data.invalid_timestamps.sum()),
                        duplicate_measurement_timestamp_extra_rows=int(data.duplicate_timestamp_extra_rows.sum()),
                        largest_measurement_step_seconds=data.largest_step_seconds.max()))
    pd.DataFrame(rec).to_csv(a.directory/'premises_summary.csv',index=False)
if __name__=='__main__':main()
