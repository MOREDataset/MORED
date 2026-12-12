"""Derive conservative channel-use recommendations from the published MORED QA tables.

No source data are modified. Hold is a scientific-use recommendation, not a deletion.
"""
import argparse
from collections import Counter
from pathlib import Path
import pandas as pd

KEY = ['component', 'entry', 'filename']
POLICY = '2026-12-12-v1'

def build(qa_dir, inventory):
    qa = pd.read_csv(qa_dir / 'file_qa.csv')
    q = qa[(qa.status == 'csv_profiled') & (qa.filename != 'Events.csv')].copy()
    inv = pd.read_csv(inventory)
    q = q.merge(inv[KEY + ['url']], on=KEY, validate='one_to_one')
    volt = pd.read_csv(qa_dir / 'voltage_review.csv')
    q = q.merge(volt[KEY + ['voltage_equals_power_pct']], on=KEY, how='left', validate='one_to_one')
    dup = Counter(q.actual_md5)
    rows = []
    for r in q.itertuples(index=False):
        flags = []
        if dup[r.actual_md5] > 1: flags.append('duplicate_source_hash')
        if r.voltage_equals_power_pct >= 98: flags.append('voltage_duplicates_power')
        if r.Vrms_zero / r.rows > .1: flags.append('extensive_zero_voltage')
        if r.Vrms_positive_outside_180_260 / r.rows > .1: flags.append('extensive_voltage_range_flags')
        if r.Vrms_negative: flags.append('negative_voltage')
        if r.real_power_negative: flags.append('negative_power')
        if r.Vrms_missing_or_nonfinite: flags.append('missing_voltage')
        if r.real_power_missing_or_nonfinite: flags.append('missing_power')
        if r.real_power_gt_0_with_zero_voltage: flags.append('positive_power_zero_voltage')
        if r.Vrms_positive_outside_180_260: flags.append('voltage_review_range')
        if r.exact_duplicate_rows: flags.append('duplicate_rows')
        if r.modal_grid_coverage_pct < 95: flags.append('coverage_below_95pct')
        severe = {'duplicate_source_hash','voltage_duplicates_power','extensive_zero_voltage','extensive_voltage_range_flags'}
        voltage_row = {'negative_voltage','missing_voltage','positive_power_zero_voltage','voltage_review_range'}
        power_row = {'negative_power','missing_power','positive_power_zero_voltage'}
        f = set(flags)
        # Conservative: hold both signals for systemic voltage anomalies until provenance
        # establishes whether the power channel was independently preserved.
        voltage = 'hold' if f & severe else ('row_review' if f & voltage_row else 'screened')
        power = 'hold' if f & severe else ('row_review' if f & power_row else 'screened')
        role = 'mains' if r.component == 'WP' or r.filename == 'Mains.csv' else 'appliance'
        data_path = f'{r.component}/{r.entry}/{r.filename}'
        rows.append(dict(policy_version=POLICY, component=r.component, entry=r.entry,
                         filename=r.filename, data_path=data_path, role=role,
                         source_md5=r.actual_md5, source_url=r.url, rows=int(r.rows),
                         observed_step_seconds=int(r.modal_step_seconds),
                         observed_grid_coverage_pct=r.modal_grid_coverage_pct,
                         timestamp_format='DD-Mon-YYYY HH:MM:SS.sss' if data_path=='WPILGT/Premises 10/TV.csv' else 'DD/MM/YYYY HH:MM:SS',
                         voltage_use=voltage, active_power_use=power,
                         flags=';'.join(flags) or 'none'))
    out = pd.DataFrame(rows)
    mains = {(r.component, r.entry): r.active_power_use for r in out.itertuples() if r.role=='mains'}
    events = set(qa.loc[(qa.status=='csv_profiled')&(qa.filename=='Events.csv'), 'entry'])
    out['nilm_pair_use'] = [
        'not_applicable' if r.component != 'WPILGT' or r.role != 'appliance'
        else 'hold_no_mains' if (r.component,r.entry) not in mains
        else 'hold_power_review' if r.active_power_use=='hold' or mains[(r.component,r.entry)]=='hold'
        else 'candidate_after_row_checks_and_alignment'
        for r in out.itertuples()]
    out['event_file_available'] = [r.component=='WPILGT' and r.entry in events for r in out.itertuples()]
    return out.sort_values(['component','entry','filename'])

if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--qa-dir',type=Path,required=True)
    p.add_argument('--inventory',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    result=build(a.qa_dir,a.inventory)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    result.to_csv(a.output,index=False)
