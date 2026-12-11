# MORED quality assurance

## Audit status (2026-12-11)

The [download inventory](../metadata/downloads.csv) lists 25 locations: 12 WP series, 10 WPILGT premises folders, 2 metadata folders, and 1 ILS folder. A location is not a verified file and the premises identifiers need reconciliation across components.

All 99 file metadata records in the published Google Drive WP and WPILGT folders were inspected on 2026-12-11. The [file inventory](../metadata/file_inventory.csv) records source sizes and provider-reported MD5 values; none of these values has been independently recalculated from downloaded bytes.

- WP: 12 CSV series (319,870,168 bytes) and 14 YAML files.
- WPILGT: 62 CSVs (1,521,575,042 bytes), comprising 9 mains, 44 appliance and 9 event files; 11 YAML files.
- Total: 99 files, 1,841,461,818 bytes; all source metadata accessible.
- Critical: Premises 9 TV.csv and Refrigerator.csv both have size 6,707,937 bytes and the same Drive-reported MD5 (fb0938de2d720f17c4c727957de2519e). Verify against original acquisition files before deciding which label or recording is wrong.
- Premises 7 lacks Events.csv and building7.yaml; the folder has four appliance CSVs and Mains.csv.
- Premises 9 lacks Mains.csv, consistent with the documented limitation.
- WP APT10.csv and APT12.csv have an anyone/commenter permission; all other 97 files have anyone/reader permissions. No permissions were changed.
- ILS is linked separately on SharePoint; it was not inventoried in this Drive audit.

The publicly visible preview of [WP/APT1.csv](https://drive.google.com/file/d/1V9t0CF1re0DFHXqDDa9hba87DNaB3Nvm/view) showed columns `timestamp`, `Vrms`, and `real_power`, date-time strings in day/month/year order and a 10-second interval in the visible excerpt. Complete raw-file transfer to the analysis workspace was blocked despite Drive metadata access. Full file bytes, complete coverage, timezone, measurement units, and all other file schemas remain unverified. No raw files were changed.

## Automated low-frequency CSV audit

Download the original files to an input directory, preserving component/premises paths. Run:

```
python scripts/qa_timeseries.py /path/to/data --spec metadata/qa_profiles.json --output /path/outside/data/qa_report.json
python -m unittest discover -s scripts -p "test_qa_timeseries.py" -v
```

The included profile applies only to WP/APT1.csv and is based on its observed preview; verify the entire file and metadata before extending that profile. Add an explicit profile for each verified schema and sampling period. All input files are inventoried with size and SHA-256; non-CSV files, unmatched files, and ambiguous profile matches are marked not_assessed. The output must be outside the data directory.

| Check | Interpretation |
| --- | --- |
| CSV structure and headers | Flag malformed or unreadable rows, absent required columns, duplicate headers. |
| Timestamp validity and ordering | Count invalid, repeated and backward timestamps without sorting the original files. |
| Sampling interval | Compare actual adjacent unique timestamp intervals to the specified nominal grid. |
| Coverage | Count distinct timestamps within the first-to-last observed span only. If any timestamp is off-grid, the exact-grid coverage is withheld; do not treat the observed span as the planned monitoring period. |
| Numeric fields | Count blanks, invalid/non-finite numeric values, negatives and configured review-range exceedances; summarize min/max. |
| Physical plausibility | Negative RMS voltage is flagged for review. Do not impose universal power maxima, reject negative active power without context, or remove genuine appliance transients. |
| Status | Checks_passed means only the implemented checks passed, not that a file is certified complete or scientifically valid. |

Raw values are preserved. No interpolation, deduplication, unit conversion, timezone assignment or correction is automatic. Keep raw and any later derived QA products separate.

## Component-specific checks requiring verified schemas

The [methodology paper](https://doi.org/10.3390/en13246737), Sections 3–4, reports 5/10 s WP, 5 s appliance ground truth, and ILS waveforms at 50 kHz with features at 4 Hz. These rates are reference expectations, not measured results for the current files.

| Component | Additional required audit |
| --- | --- |
| WP | Verify voltage and active-power units, meter-specific operating ranges, loss-of-power periods, persistent values, sampling discontinuities and clock changes. Derive energy only over valid documented intervals. |
| WPILGT | Establish meter-to-appliance mapping, co-coverage, timing alignment and aggregate-minus-submeter residuals. Missing unmonitored loads mean the aggregate is not expected to equal the sum. Flag sustained negative residuals for review only after unit and meter alignment. |
| ILS | Inventory physical appliance instances, classes, takes, waveform and feature pairs. Verify TDMS channel metadata, sample counts and time increments; check waveform clipping only against known acquisition limits. For paired compatible windows compare RMS voltage/current and power derived from waveforms with the recorded features, accounting for phase and window definitions. |
| Events | Verify event timestamps and clock basis, equipment or take identifiers, state vocabulary, duplicate/conflicting labels, sequence consistency, and whether labeled events align with observed state transitions. The paper describes threshold-derived on/off labels for WPILGT; an abrupt change alone is not an error. |
| YAML | Parse safely, check documented NILM schema, unique identifiers, channel references, units, sampling periods and consistency with the measurement files. |

## Release gate

Do not claim complete QA until every download is resolved, every file inventoried, every known series has a verified profile, event and metadata links have been checked, and ILS waveforms/feature records are assessed. Retain QA count summaries, rule versions, file checksums and an issues register. Report coverage by premises and component; publish only privacy-reviewed aggregate QA results. Consult rights holders before publishing any corrected or mirrored files.
