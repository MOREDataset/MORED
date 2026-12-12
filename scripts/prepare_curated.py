"""Build a local MORED low-frequency curated candidate from checksum-matched source files.

Original CSV/YAML files are never modified. Requires pandas and numpy.
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import numpy as np
import pandas as pd

FLAGS = {
    'voltage_missing_or_nonfinite': 1,
    'negative_voltage_masked': 2,
    'power_missing_or_nonfinite': 4,
    'negative_power_retained': 8,
    'positive_power_zero_voltage': 16,
    'voltage_review_range': 32,
}
DATE_FORMATS = ('%d/%m/%Y %H:%M:%S','%d-%b-%Y %H:%M:%S.%f')

def digest(path, algorithm):
    with path.open('rb') as f:
        return hashlib.file_digest(f, algorithm).hexdigest()

def canonical_timestamp(s):
    t = pd.to_datetime(s, format=DATE_FORMATS[0], errors='coerce')
    if t.isna().any():
        ix=t.isna()
        t.loc[ix]=pd.to_datetime(s.loc[ix], format=DATE_FORMATS[1], errors='coerce')
    if t.isna().any():
        raise ValueError('Unparseable timestamp; source requires review')
    if (t.dt.microsecond != 0).any() or (t.dt.nanosecond != 0).any():
        raise ValueError('Unexpected subsecond timestamp, refusing lossy conversion')
    if not t.is_monotonic_increasing or t.duplicated().any():
        raise ValueError('Unexpected ordering or conflicting timestamp after exact deduplication')
    text = t.astype(str).str.replace(' ','T',regex=False)
    date_only = text.str.len() == 10
    text.loc[date_only] += 'T00:00:00'
    return text

def measurement(d):
    if list(d.columns)!=['timestamp','Vrms','real_power']:
        raise ValueError('Unexpected measurement schema')
    n=len(d)
    d=d.drop_duplicates().copy()
    d['timestamp']=canonical_timestamp(d.timestamp)
    v=pd.to_numeric(d.Vrms,errors='coerce')
    p=pd.to_numeric(d.real_power,errors='coerce')
    fv=np.isfinite(v); fp=np.isfinite(p)
    masks={
        'voltage_missing_or_nonfinite': ~fv,
        'negative_voltage_masked': fv & (v<0),
        'power_missing_or_nonfinite': ~fp,
        'negative_power_retained': fp & (p<0),
        'positive_power_zero_voltage': fv & fp & (v==0) & (p>0),
        'voltage_review_range': fv & (v>0) & ((v<180)|(v>260)),
    }
    quality=np.zeros(len(d),dtype=np.uint8)
    for name, mask in masks.items():
        quality[mask.to_numpy()]=quality[mask.to_numpy()] | FLAGS[name]
    # Preserve the original numeric token and precision for every retained finite value.
    d.loc[~fv | (v<0),'Vrms']=''
    d.loc[~fp,'real_power']=''
    d['quality_flag']=quality
    return d, {'exact_duplicate_rows_removed':n-len(d),
               'flagged_rows':int((quality!=0).sum()),
               **{name:int(mask.sum()) for name,mask in masks.items()}}

def events(d, held):
    if list(d.columns)!=['Timestamps','Labels']:
        raise ValueError('Unexpected event schema')
    n=len(d)
    d=d.drop_duplicates().copy()
    d['Timestamps']=canonical_timestamp(d.Timestamps)
    # Preserve original labels and whitespace; derived columns never infer OFF states.
    labels=d.Labels.str.split().str.join(' ')
    if (labels=='').any():
        raise ValueError('Unexpected blank event label')
    held_map={x:' '.join(t for t in x.split() if t in held) for x in labels.unique()}
    d['labels_normalized']=labels
    d['held_labels']=labels.map(held_map)
    return d, {'exact_duplicate_rows_removed':n-len(d),'event_rows_with_held_labels':int((d.held_labels!='').sum())}

def read_csv(path):
    return pd.read_csv(path,dtype=str,keep_default_na=False)

def write_records(path, rows):
    cols=list(dict.fromkeys(k for r in rows for k in r))
    with path.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=cols);w.writeheader();w.writerows(rows)

def build(root, inventory_file, manifest_file, output):
    root=root.resolve();output=output.resolve()
    if output==root or root in output.parents or output in root.parents:
        raise ValueError('Output must be separate from and not contain raw source directory')
    if output.exists():
        raise FileExistsError('Refusing to overwrite an existing output directory')
    inv=list(csv.DictReader(inventory_file.open(encoding='utf-8-sig')))
    use=list(csv.DictReader(manifest_file.open(encoding='utf-8-sig')))
    mapping={r['data_path']:r for r in use}
    if len(mapping)!=len(use):raise ValueError('Duplicate channel paths')
    source_paths={f"{r['component']}/{r['entry']}/{r['filename']}" for r in inv if r['filename'].endswith('.csv') and r['filename']!='Events.csv'}
    if set(mapping)!=source_paths:raise ValueError('Manifest and inventory measurement paths differ')
    for r in inv:
        path=f"{r['component']}/{r['entry']}/{r['filename']}"
        src=root/path
        if src.resolve().is_relative_to(root) is False or not src.is_file():
            raise ValueError('Source missing or outside source root: '+path)
        if src.stat().st_size!=int(r['size_bytes']) or digest(src,'md5')!=r['drive_md5']:
            raise ValueError('Source checksum/size mismatch: '+path)
        if path in mapping and mapping[path]['source_md5']!=r['drive_md5']:
            raise ValueError('Manifest and inventory checksum mismatch: '+path)
    output.mkdir(parents=True)
    records=[]
    for r in inv:
        path=f"{r['component']}/{r['entry']}/{r['filename']}"
        src=root/path
        record=dict(component=r['component'],entry=r['entry'],filename=r['filename'],source_md5=r['drive_md5'])
        if path in mapping:
            m=mapping[path]
            record.update(source_rows=int(float(m['rows'])),voltage_use=m['voltage_use'],active_power_use=m['active_power_use'],nilm_pair_use=m['nilm_pair_use'],channel_flags=m['flags'])
            if 'hold' in (m['voltage_use'],m['active_power_use']):
                record.update(action='held_not_exported',output_rows=0);records.append(record);print(path,'HELD',flush=True);continue
            d=read_csv(src)
            if len(d)!=int(float(m['rows'])):raise ValueError('Source rows mismatch: '+path)
            result,counts=measurement(d)
            record['action']='measurement_exported'
        elif r['filename']=='Events.csv':
            held={Path(m['filename']).stem for m in use if m['component']==r['component'] and m['entry']==r['entry'] and 'hold' in (m['voltage_use'],m['active_power_use'])}
            d=read_csv(src)
            record['source_rows']=len(d)
            result,counts=events(d,held)
            record['action']='event_exported'
        else:
            record['action']='legacy_metadata_not_copied'
            records.append(record);continue
        target=output/path
        target.parent.mkdir(parents=True,exist_ok=True)
        result.to_csv(target,index=False,lineterminator='\n')
        record.update(counts,output_rows=len(result),output_sha256=digest(target,'sha256'),output_bytes=target.stat().st_size)
        if record['source_rows']!=record['output_rows']+record['exact_duplicate_rows_removed']:
            raise ValueError('Row accounting failed: '+path)
        records.append(record)
        print(path,record['action'],record['output_rows'],flush=True)
    write_records(output/'processing_log.csv',records)
    write_records(output/'channel_usage.csv',use)
    (output/'build_metadata.json').write_text(json.dumps({
        'status':'local_curated_candidate_not_published',
        'policy_versions':sorted(set(r['policy_version'] for r in use)),
        'timestamp':'ISO 8601 naive, original declared clock not independently verified',
        'flags':FLAGS,'input_inventory_sha256':digest(inventory_file,'sha256'),
        'channel_usage_sha256':digest(manifest_file,'sha256'),
        'pandas_version':pd.__version__,'numpy_version':np.__version__,
        'notes':f'{sum(r["action"]=="held_not_exported" for r in records)} held measurement files omitted; event labels remain unchanged and held-label occurrences are identified. No YAML copied; see source inventory and metadata reconciliation. No resampling, interpolation or inferred values.'
    },indent=2)+'\n',encoding='utf-8')
    return records

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('root',type=Path);p.add_argument('--inventory',type=Path,required=True)
    p.add_argument('--manifest',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();build(a.root,a.inventory,a.manifest,a.output)
