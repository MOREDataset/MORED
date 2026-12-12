"""Check MORED building counts and referenced filenames against the downloaded inventory."""
import argparse, csv, re
from pathlib import Path
import yaml

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('root',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
    findings=[]
    def add(c,entry,check,value,detail):findings.append(dict(component=c,entry=entry,check=check,result=value,detail=detail))
    for c in ['WP','WPILGT']:
        root=a.root/c; meta=root/'Metadata'; groups={int(x.name.split()[-1]):x for x in root.glob('Premises *') if x.is_dir()}
        y=yaml.safe_load((meta/'dataset.yaml').read_text(encoding='utf-8-sig'))
        declared=y.get('number_of_buildings')
        add(c,'dataset.yaml','declared_building_count','match' if declared==len(groups) else 'mismatch',f'declared={declared}; folders={len(groups)}')
        add(c,'dataset.yaml','declared_timezone','declared_not_independently_verified',str(y.get('timezone')))
        for n,folder in sorted(groups.items()):
            f=meta/f'building{n}.yaml'; files={x.name for x in folder.glob('*.csv') if x.name!='Events.csv'}
            if not f.exists():
                add(c,folder.name,'building_yaml','missing',f.name);continue
            y=yaml.safe_load(f.read_text(encoding='utf-8-sig'));refs=set()
            for meter,info in y.get('elec_meters',{}).items():
                location=info.get('data_location')
                if location in ('none',None):continue
                basename=Path(location).name;refs.add(basename)
                add(c,folder.name,'meter_filename','match' if basename in files else 'mismatch',f'meter {meter}: {basename}')
            for name in sorted(files-refs):
                add(c,folder.name,'unreferenced_published_csv','review',name)
            meters=set(y.get('elec_meters',{}))
            for app in y.get('appliances') or []:
                for meter in app.get('meters',[]):
                    if meter not in meters:add(c,folder.name,'appliance_meter_reference','mismatch',f'meter {meter}')
    a.output.parent.mkdir(parents=True,exist_ok=True)
    with a.output.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=['component','entry','check','result','detail']);w.writeheader();w.writerows(findings)
if __name__=='__main__':main()
