"""Read-only audit of MORED WP/WPILGT published files. Python 3, pandas/numpy/PyYAML."""
import argparse, csv, hashlib, json
from pathlib import Path
from collections import Counter
import numpy as np
import pandas as pd
import yaml

def md5(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f, 'md5').hexdigest()

def parse_time(s):
    t = pd.to_datetime(s, format='%d/%m/%Y %H:%M:%S', errors='coerce')
    missing = t.isna()
    if missing.any():
        t.loc[missing] = pd.to_datetime(s.loc[missing], format='%d-%b-%Y %H:%M:%S.%f', errors='coerce')
    return t

def profile_time(t):
    good = t.dropna()
    distinct = pd.DatetimeIndex(good.unique()).sort_values()
    diffs = good.diff().dt.total_seconds()
    steps = np.diff(distinct.asi8)//10**9
    counts = Counter(steps.tolist())
    mode = counts.most_common(1)[0][0] if counts else None
    out = {'invalid_timestamps': int(t.isna().sum()), 'first_timestamp': str(distinct[0]) if len(distinct) else '',
        'last_timestamp': str(distinct[-1]) if len(distinct) else '', 'unique_timestamps':len(distinct),
        'duplicate_timestamp_extra_rows': int(len(good)-len(distinct)), 'backward_steps':int((diffs<0).sum()),
        'modal_step_seconds':mode, 'modal_step_fraction':round(counts[mode]/len(steps),6) if mode else None,
        'largest_step_seconds':int(steps.max()) if len(steps) else None}
    if mode:
        out['steps_gt_mode'] = int((steps>mode).sum())
        out['steps_not_multiple_of_mode'] = int((steps%mode!=0).sum())
        out['grid_aligned_to_first'] = int(((distinct.asi8-distinct.asi8[0])//10**9%mode==0).sum())
        out['span_expected_slots_at_mode'] = int((distinct.asi8[-1]-distinct.asi8[0])//10**9//mode+1)
        out['modal_grid_coverage_pct'] = round(100*out['grid_aligned_to_first']/out['span_expected_slots_at_mode'],5)
    return out, distinct

def profile_values(d, o):
    for c in ('Vrms','real_power'):
        numeric = pd.to_numeric(d[c],errors='coerce')
        finite = np.isfinite(numeric); v=numeric[finite]
        o[c+'_missing_or_nonfinite'] = int((~finite).sum())
        o[c+'_negative'] = int((v<0).sum())
        o[c+'_zero'] = int((v==0).sum())
        for key, val in [('min',v.min()),('p01',v.quantile(.01)),('median',v.median()),('p99',v.quantile(.99)),('max',v.max())]:
            o[c+'_'+key] = round(float(val),5) if len(v) else None
        if c=='Vrms':
            o['Vrms_positive_outside_180_260'] = int(((v>0)&((v<180)|(v>260))).sum())
        if c=='real_power':
            o['real_power_gt_0_with_zero_voltage'] = int(((numeric>0)&(pd.to_numeric(d.Vrms,errors='coerce')==0)).sum())

def write_csv(path, rows):
    cols=list(dict.fromkeys(k for r in rows for k in r))
    with path.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=cols);w.writeheader();w.writerows(rows)

def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('root',type=Path,help='Root containing WP/ and WPILGT/ as in inventory')
    a.add_argument('--inventory',type=Path,required=True)
    a.add_argument('--output',type=Path,required=True)
    args=a.parse_args();args.output.mkdir(parents=True,exist_ok=True)
    inventory=list(csv.DictReader(args.inventory.open(encoding='utf-8-sig')))
    results=[]; links=[]; metadata=[]; event_labels=[]
    groups={}
    for r in inventory:
        groups.setdefault((r['component'],r['entry']),[]).append(r)
    for (comp,entry), group in groups.items():
        group_indices={}; events=None
        for r in group:
            name=r['filename'];p=args.root/comp/entry/name
            o={'component':comp,'entry':entry,'filename':name,'expected_bytes':int(r['size_bytes']),'expected_md5':r['drive_md5']}
            results.append(o)
            if not p.is_file():o['status']='missing';continue
            o['actual_bytes']=p.stat().st_size;o['actual_md5']=md5(p)
            if o['actual_md5']!=o['expected_md5'] or o['actual_bytes']!=o['expected_bytes']:
                o['status']='checksum_mismatch';continue
            try:
                if p.suffix.lower()=='.yaml':
                    y=yaml.safe_load(p.read_text(encoding='utf-8-sig'));o['status']='yaml_parsed'
                    metadata.append({'component':comp,'entry':entry,'filename':name,'top_level_keys':','.join(map(str,y.keys())) if isinstance(y,dict) else type(y).__name__})
                    continue
                d=pd.read_csv(p, dtype=str, keep_default_na=False)
                o.update(rows=len(d),columns='|'.join(d.columns),exact_duplicate_rows=int(d.duplicated().sum()))
                is_event=name.lower()=='events.csv'
                expected=['Timestamps','Labels'] if is_event else ['timestamp','Vrms','real_power']
                if list(d.columns)!=expected:
                    o['status']='unexpected_schema';continue
                t=parse_time(d[expected[0]])
                times, index=profile_time(t);o.update(times)
                dup=t.notna()&t.duplicated(keep=False)
                if dup.any():
                    subset=d.loc[dup].copy();subset['__parsed_time']=t[dup]
                    o['conflicting_duplicate_timestamps']=int((subset.drop(columns=expected[0]).drop_duplicates().groupby('__parsed_time').size()>1).sum())
                else:o['conflicting_duplicate_timestamps']=0
                if is_event:
                    normalized=d.Labels.str.split().str.join(' ')
                    o['blank_labels']=int((normalized=='').sum())
                    o['label_combinations']=int(normalized.nunique())
                    o['rows_whitespace_normalized']=int((normalized!=d.Labels).sum())
                    events=(t,normalized)
                else:
                    profile_values(d,o);group_indices[p.stem]=index
                o['status']='csv_profiled'
            except Exception as e:
                o['status']='parse_error';o['error']=str(e)
            finally:
                print(comp,entry,name,o['status'],o.get('rows',''),flush=True)
        if comp=='WPILGT' and entry!='Metadata':
            mains=group_indices.get('Mains')
            for name,index in group_indices.items():
                if name=='Mains':continue
                links.append({'component':comp,'entry':entry,'appliance':name,'unique_appliance_timestamps':len(index),
                  'mains_present':mains is not None,'appliance_timestamps_also_in_mains':len(index.intersection(mains)) if mains is not None else None,
                  'unique_mains_timestamps':len(mains) if mains is not None else None})
            if events is not None:
                t,lab=events
                token_set=sorted({token for label in lab.unique() for token in label.split()})
                for token in token_set:
                    mask=lab.str.contains(r'(?:^| )'+__import__('re').escape(token)+r'(?: |$)',regex=True)
                    ev=t[mask].dropna();idx=group_indices.get(token)
                    event_labels.append({'entry':entry,'label':token,'event_rows':int(mask.sum()),'appliance_file_present':idx is not None,
                        'event_rows_matching_appliance_timestamp':int(ev.isin(idx).sum()) if idx is not None else None,
                        'event_rows_matching_mains_timestamp':int(ev.isin(mains).sum()) if mains is not None else None})
    write_csv(args.output/'file_qa.csv',results)
    write_csv(args.output/'mains_alignment.csv',links)
    write_csv(args.output/'event_label_alignment.csv',event_labels)
    write_csv(args.output/'yaml_qa.csv',metadata)
    print(Counter(r['status'] for r in results))
if __name__=='__main__':main()
