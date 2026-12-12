"""Independently verify persisted curated candidate output against audited source totals."""
import argparse
import hashlib
import json
from pathlib import Path
import pandas as pd
import numpy as np
from prepare_curated import FLAGS

def validate(output, qa_dir):
    log=pd.read_csv(output/'processing_log.csv')
    q=pd.read_csv(qa_dir/'file_qa.csv')
    usage=pd.read_csv(output/'channel_usage.csv')
    m=log.merge(q,on=['component','entry','filename'],validate='one_to_one',suffixes=('','_qa'))
    assert len(m)==len(log)==len(q)
    qc_to_source={
        'voltage_missing_or_nonfinite':'Vrms_missing_or_nonfinite',
        'negative_voltage_masked':'Vrms_negative',
        'power_missing_or_nonfinite':'real_power_missing_or_nonfinite',
        'negative_power_retained':'real_power_negative',
        'positive_power_zero_voltage':'real_power_gt_0_with_zero_voltage',
        'voltage_review_range':'Vrms_positive_outside_180_260',
    }
    outputs=[]
    for r in m.itertuples(index=False):
        path=output/r.component/r.entry/r.filename
        if r.action not in ('measurement_exported','event_exported'):
            if path.exists():raise ValueError(f'Unexpected excluded path: {path}')
            continue
        if int(r.source_rows)!=int(r.rows):raise ValueError(f'Source row count mismatch: {path}')
        if int(r.exact_duplicate_rows_removed)!=int(r.exact_duplicate_rows):raise ValueError(f'Deduplication mismatch: {path}')
        with path.open('rb') as f:
            if hashlib.file_digest(f,'sha256').hexdigest()!=r.output_sha256:raise ValueError(f'SHA256 mismatch: {path}')
        count=0;last=None;flags={k:0 for k in FLAGS};flagged=0;held=0
        is_event=r.action=='event_exported'
        if is_event:
            selected=usage[(usage.component==r.component)&(usage.entry==r.entry)]
            held_tokens={Path(x.filename).stem for x in selected.itertuples() if 'hold' in (x.voltage_use,x.active_power_use)}
        for d in pd.read_csv(path,dtype=str,keep_default_na=False,chunksize=250000):
            expected=['Timestamps','Labels','labels_normalized','held_labels'] if is_event else ['timestamp','Vrms','real_power','quality_flag']
            if list(d.columns)!=expected:raise ValueError(f'Output schema mismatch: {path}')
            t=d[expected[0]]
            if not t.str.fullmatch(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}').all() or not t.is_monotonic_increasing or t.duplicated().any() or (last is not None and t.iloc[0]<=last):
                raise ValueError(f'Output timestamps invalid: {path}')
            last=t.iloc[-1];count+=len(d)
            if is_event:
                if not (d.Labels.str.split().str.join(' ')==d.labels_normalized).all():raise ValueError(f'Event normalization mismatch: {path}')
                held_map={x:' '.join(t for t in x.split() if t in held_tokens) for x in d.labels_normalized.unique()}
                if not (d.labels_normalized.map(held_map)==d.held_labels).all():raise ValueError(f'Held event label mismatch: {path}')
                held+=int((d.held_labels!='').sum())
            else:
                raw_flag=pd.to_numeric(d.quality_flag,errors='raise')
                if ((raw_flag<0)|(raw_flag>63)|(raw_flag%1!=0)).any():raise ValueError(f'Unknown flag bits: {path}')
                flag=raw_flag.to_numpy(dtype=np.uint8)
                flagged+=int((flag!=0).sum())
                for k,b in FLAGS.items():flags[k]+=int(((flag&b)!=0).sum())
                if not np.array_equal(d.Vrms.eq('').to_numpy(), (flag&3)!=0):raise ValueError(f'Voltage mask mismatch: {path}')
                if not np.array_equal(d.real_power.eq('').to_numpy(), (flag&4)!=0):raise ValueError(f'Power mask mismatch: {path}')
        if count!=int(r.output_rows):raise ValueError(f'Output row count mismatch: {path}')
        if is_event:
            if held!=int(r.event_rows_with_held_labels):raise ValueError(f'Held label count mismatch: {path}')
        else:
            if flagged!=int(r.flagged_rows):raise ValueError(f'Flagged count mismatch: {path}')
            for k,v in flags.items():
                if v!=int(getattr(r,k)) or v!=int(getattr(r,qc_to_source[k])):raise ValueError(f'Source QA flag mismatch ({k}): {path}')
        outputs.append({'component':r.component,'entry':r.entry,'filename':r.filename,'output_rows':count,'status':'verified'})
        print(r.component,r.entry,r.filename,'verified',count,flush=True)
    report={'status':'passed','verified_outputs':len(outputs),
            'verified_measurement_files':int((log.action=='measurement_exported').sum()),
            'verified_event_files':int((log.action=='event_exported').sum()),
            'held_measurement_files':int((log.action=='held_not_exported').sum()),
            'legacy_metadata_not_copied':int((log.action=='legacy_metadata_not_copied').sum()),
            'measurement_rows':int(log.loc[log.action=='measurement_exported','output_rows'].sum()),
            'event_rows':int(log.loc[log.action=='event_exported','output_rows'].sum()),
            'duplicate_rows_removed':int(log.exact_duplicate_rows_removed.sum()),
            'measurement_rows_flagged':int(log.flagged_rows.sum()),
            'event_rows_with_held_labels':int(log.event_rows_with_held_labels.sum())}
    (output/'validation_summary.json').write_text(json.dumps(report,indent=2)+'\n')
    pd.DataFrame(outputs).to_csv(output/'validation_files.csv',index=False)
    components={}
    for comp,g in usage.groupby('component'):
        available=g[(g.voltage_use!='hold')&(g.active_power_use!='hold')]
        components[comp]={'source_premises_entries':int(g.entry.nunique()),'candidate_premises_with_measurements':int(available.entry.nunique()),'candidate_mains_files':int((available.role=='mains').sum()),'candidate_appliance_files':int((available.role=='appliance').sum()),'candidate_event_files':int(((log.component==comp)&(log.action=='event_exported')).sum()),'candidate_measurement_rows':int(log.loc[(log.component==comp)&(log.action=='measurement_exported'),'output_rows'].sum()),'candidate_event_rows':int(log.loc[(log.component==comp)&(log.action=='event_exported'),'output_rows'].sum()),'observed_sampling_seconds':sorted(int(x) for x in available.observed_step_seconds.unique())}
    metadata={'title':'MORED low-frequency curated candidate','status':'not published; provisional quality-screened derivative','source_article_doi':'10.3390/en13246737','components':components,'timestamp_representation':'ISO 8601 local/naive; source YAML declares GMT+01:00; actual timezone and DST handling not independently verified','measurement_fields':{'timestamp':'Canonical timestamp, no timezone suffix','Vrms':'Source RMS voltage, reported in volts; invalid/missing and negative values blanked','real_power':'Source active power, reported in watts; nonfinite/missing values blanked; negative finite values flagged and retained','quality_flag':'Sum of independent bit flags; zero means none of the specified row flags'},'row_flag_bits':FLAGS,'event_fields':{'Timestamps':'Canonical timestamp','Labels':'Original label string','labels_normalized':'Whitespace-normalized label string','held_labels':'Labels associated with held channels; empty means none of those labels are held'},'license':'Redistribution rights not confirmed; do not publish candidate measurements yet','remarks':'Counts are download entries, not unique household identities. ILS excluded; source YAML not copied; use source inventory and filename reconciliation.'}
    (output/'dataset_metadata.json').write_text(json.dumps(metadata,indent=2)+'\n')
    return report

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('output',type=Path);a.add_argument('--qa-dir',required=True,type=Path)
    args=a.parse_args();print(json.dumps(validate(args.output,args.qa_dir),indent=2))
