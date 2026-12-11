"""Create a local byte-level inventory; no timestamp or unit assumptions."""
import argparse
import csv
import hashlib
import json
from pathlib import Path

def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

def inspect_csv(path):
    try:
        with path.open("r", encoding="utf-8-sig", newline="") as f:
            sample = f.read(8192)
            f.seek(0)
            try:
                dialect = csv.Sniffer().sniff(sample, delimiters=",;\t")
            except csv.Error:
                dialect = "excel"
            reader = csv.reader(f, dialect)
            first = next(reader, [])
            records = sum(1 for _ in reader) + bool(first)
        return json.dumps(first, ensure_ascii=False), records, ""
    except (OSError, UnicodeError, csv.Error) as exc:
        return "", "", str(exc)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    root = args.root.resolve()
    if not root.is_dir():
        p.error("root must be a directory")
    out = args.output.resolve()
    files = sorted(x for x in root.rglob("*") if x.is_file() and not x.is_symlink() and x.resolve() != out)
    with out.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["relative_path","size_bytes","sha256","first_csv_record_json","csv_records_including_first","csv_parse_error"])
        for path in files:
            first, count, error = inspect_csv(path) if path.suffix.lower() == ".csv" else ("", "", "")
            writer.writerow([path.relative_to(root).as_posix(),path.stat().st_size,digest(path),first,count,error])
    print(f"Inventoried {len(files)} files into {out}")

if __name__ == "__main__":
    main()
