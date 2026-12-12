"""Read-only, explicit-schema QA for MORED low-frequency CSV time series."""
import argparse
import csv
import hashlib
import json
import math
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path


def sha256(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for part in iter(lambda: f.read(1024 * 1024), b''):
            h.update(part)
    return h.hexdigest()


def microseconds(delta):
    return (delta.days * 86400 + delta.seconds) * 1_000_000 + delta.microseconds


def audit(path, spec):
    report = {'file': str(path.name), 'size_bytes': path.stat().st_size,
              'sha256': sha256(path), 'status': 'not_assessed', 'issues': []}
    columns = spec.get('numeric_columns', {})
    tcol = spec['timestamp_column']
    fmt = spec['timestamp_format']
    expected = spec.get('expected_interval_seconds')
    step = round(expected * 1_000_000) if expected is not None else None
    if step is not None and step <= 0:
        raise ValueError('Interval must be positive')
    stamps = set()
    counts = Counter()
    metrics = {name: {'missing': 0, 'invalid': 0, 'negative': 0, 'outside_review_range': 0,
                      'min': None, 'max': None} for name in columns}
    previous = None
    try:
        with path.open('r', encoding=spec.get('encoding', 'utf-8-sig'), newline='') as f:
            reader = csv.reader(f, delimiter=spec.get('delimiter', ','), strict=True)
            header = next(reader, [])
            report['headers'] = header
            if not header or len(set(header)) != len(header) or any(c not in header for c in [tcol, *columns]):
                report['issues'].append('missing_required_columns_or_duplicate_header')
                return report
            for row in reader:
                counts['rows'] += 1
                if len(row) != len(header):
                    counts['malformed_rows'] += 1
                    continue
                record = dict(zip(header, row))
                try:
                    stamp = datetime.strptime(record[tcol].strip(), fmt)
                except ValueError:
                    counts['invalid_timestamps'] += 1
                else:
                    if previous is not None and stamp < previous:
                        counts['backward_transitions'] += 1
                    previous = stamp
                    if stamp in stamps:
                        counts['duplicate_timestamps'] += 1
                    stamps.add(stamp)
                for name, cfg in columns.items():
                    val = record[name].strip()
                    m = metrics[name]
                    if not val:
                        m['missing'] += 1
                        continue
                    try:
                        value = float(val)
                        if not math.isfinite(value):
                            raise ValueError('non-finite')
                    except ValueError:
                        m['invalid'] += 1
                        continue
                    m['negative'] += int(value < 0)
                    if (cfg.get('review_min') is not None and value < cfg['review_min']) or (cfg.get('review_max') is not None and value > cfg['review_max']):
                        m['outside_review_range'] += 1
                    m['min'] = value if m['min'] is None else min(m['min'], value)
                    m['max'] = value if m['max'] is None else max(m['max'], value)
    except (OSError, UnicodeError, csv.Error) as exc:
        report['issues'].append(f'read_error:{type(exc).__name__}')
        return report
    ordered = sorted(stamps)
    intervals = Counter(microseconds(b - a) for a, b in zip(ordered, ordered[1:]))
    report.update({key: counts[key] for key in ('rows', 'malformed_rows', 'invalid_timestamps', 'backward_transitions', 'duplicate_timestamps')})
    report.update({'unique_timestamps': len(ordered), 'first_timestamp': ordered[0].isoformat() if ordered else None,
                   'last_timestamp': ordered[-1].isoformat() if ordered else None,
                   'timezone': spec.get('timezone', 'unspecified'), 'expected_interval_seconds': expected,
                   'common_intervals_seconds': [[k / 1e6, v] for k, v in intervals.most_common(5)],
                   'expected_grid_records': None, 'missing_grid_records': None, 'coverage_fraction': None,
                   'off_grid_timestamps': None, 'gap_intervals': None, 'longest_gap_seconds': max(intervals, default=0) / 1e6 if intervals else None,
                   'numeric_metrics': metrics})
    if ordered and step:
        off_grid = sum(microseconds(s - ordered[0]) % step != 0 for s in ordered)
        report['off_grid_timestamps'] = off_grid
        report['gap_intervals'] = sum(n for gap, n in intervals.items() if gap > step)
        if off_grid == 0:
            grid_records = microseconds(ordered[-1] - ordered[0]) // step + 1
            report.update(expected_grid_records=grid_records, missing_grid_records=grid_records - len(ordered),
                          coverage_fraction=len(ordered) / grid_records)
    for key in ('malformed_rows', 'invalid_timestamps', 'backward_transitions', 'duplicate_timestamps', 'off_grid_timestamps', 'missing_grid_records'):
        if report.get(key):
            report['issues'].append(key)
    for name, m in metrics.items():
        for key in ('missing', 'invalid', 'outside_review_range'):
            if m[key]:
                report['issues'].append(f'{name}:{key}')
    if not ordered:
        report['issues'].append('no_valid_timestamps')
    if expected is None:
        report['issues'].append('nominal_interval_not_verified')
    report['status'] = 'review' if report['issues'] else 'checks_passed'
    return report


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('root', type=Path)
    p.add_argument('--spec', type=Path, required=True, help='JSON list of explicit per-file glob profiles')
    p.add_argument('--output', type=Path, required=True)
    args = p.parse_args()
    root = args.root.resolve()
    if not root.is_dir():
        p.error('root must be a directory')
    out = args.output.resolve()
    if out == args.spec.resolve() or out.is_relative_to(root):
        p.error('write output outside the input data directory')
    specs = json.loads(args.spec.read_text(encoding='utf-8'))
    inventory = []
    for path in sorted(root.rglob('*')):
        if not path.is_file() or path.is_symlink():
            continue
        rel = path.relative_to(root).as_posix()
        profiles = [s for s in specs if path.relative_to(root).match(s['glob'])]
        if len(profiles) == 1 and path.suffix.lower() == '.csv':
            entry = audit(path, profiles[0])
        else:
            entry = {'file': path.name, 'sha256': sha256(path), 'size_bytes': path.stat().st_size,
                     'status': 'not_assessed', 'issues': ['no_unique_csv_profile']}
        entry['relative_path'] = rel
        inventory.append(entry)
    out.write_text(json.dumps(inventory, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    print(json.dumps(dict(Counter(x['status'] for x in inventory))))


if __name__ == '__main__':
    main()
