# MORED low-frequency curated candidate

The original acquisition files are not available to the project owner for this curation. No replacement voltage, power, appliance identity, or clock correction is inferred. The historical WP/WPILGT files remain the unchanged primary release; this is a separately generated, provisional derivative using the [published file inventory](../metadata/file_inventory.csv) and the [channel-use policy](../metadata/channel_usage.csv). ILS is not included.

## Processing policy

- Verify every source file's size and MD5 against the inventory before processing. A mismatch terminates the build.
- Hold the eleven channels identified by the revised policy: WP APT7 and APT10; WPILGT P1 Washing_machine, P3 Mains and Refrigerator, P4 Mains, P7 Refrigerator, P8 TV, P9 Refrigerator and TV, P10 Refrigerator. APT10 is fully contained within APT12, and P1 Washing_machine has nominal 230 V readings consistent with emonPi's fallback mode. These are omitted from the conservative candidate, not deleted from the original release. In particular, suspect voltage does not prove active power is incorrect.
- Preserve other channels' source sampling intervals (5 or 10 s), ordering, gaps, finite numeric values and precision, except physically impossible negative RMS voltage is blanked. Blanks also represent missing/non-finite input. Retain finite negative active power pending context, flag inconsistent positive power at zero voltage, and flag positive voltage outside 180–260 V (diagnostic heuristic, not a device limit). Do not reconstruct or impute data.
- Standardize the two source timestamp formats to ISO 8601, with no timezone suffix. Both source dataset YAMLs declare GMT+01:00, but actual clock/DST handling is unverified. Deduplicate only exactly identical source rows; fail on conflicting timestamps or unexpected ordering.
- Preserve all nine event CSVs. The original label string remains unchanged, a separate whitespace-normalized string is provided, and a separate field records labels that refer to held channels. A held label is not evidence of an OFF state. Events remain timestamp-aligned but physical on/off truth is not independently validated. P7 still lacks an event file, and P9 lacks mains.
- Do not copy legacy YAML files (some references are inconsistent). Provide the source-to-file manifest, corrected structural counts, data dictionary and [filename reconciliation worksheet](../metadata/filename_reconciliation.csv); unresolved physical meter identity or personal metadata are not inferred.

## Data dictionary

Measurement CSVs retain their original filenames and columns:

| Field | Meaning |
|---|---|
| timestamp | ISO 8601 naive local timestamp, YYYY-MM-DDTHH:MM:SS. No UTC/DST conversion. |
| Vrms | RMS voltage as reported in V; blank for nonfinite/missing or negative input. |
| real_power | Active power as reported in W; blank for nonfinite/missing input. |
| quality_flag | Nonnegative bitmask; 0 means no specified row-level flags, not independent calibration or validation. |

Multiple independent flag bits may be summed (e.g., 10 means negative voltage masked and negative power retained):

| Bit value | Flag | Action |
|---:|---|---|
| 1 | Voltage missing or nonfinite | Blank voltage |
| 2 | Negative RMS voltage | Blank voltage |
| 4 | Active power missing or nonfinite | Blank power |
| 8 | Negative finite active power | Preserve; review |
| 16 | Positive power with zero voltage | Preserve; review both |
| 32 | Positive voltage outside 180–260 V diagnostic range | Preserve; review voltage |

Event CSVs contain `Timestamps` (ISO 8601 naive), `Labels` (original unchanged text), `labels_normalized` (whitespace normalized), and `held_labels` (tokens corresponding to omitted channels). Do not treat held labels as absent appliances or assign a physical operating state based on this field.

## Build and validate locally

Use Python 3.12, pandas and NumPy. Arrange the exact original downloads at paths listed in the source inventory, e.g. `WP/Premises 1/APT1.csv` and `WPILGT/Premises 1/Mains.csv`. The output must not exist and must be outside the raw source directory.

```sh
python -m pip install pandas numpy
python -m unittest discover -s scripts -p "test_prepare_curated.py" -v
python scripts/prepare_curated.py /path/to/raw --inventory metadata/file_inventory.csv --manifest metadata/channel_usage.csv --output /path/to/mored_candidate
python scripts/validate_curated.py /path/to/mored_candidate --qa-dir metadata/qa
```

A failed build may leave a partial output directory: do not use it. Create a fresh output path for a rerun. The validator requires full source QA tables and checks persisted output hashes, row accounting, timestamps, flags, missing-value masks, event normalization, held labels and excluded paths. It does not certify measurement calibration or scientific suitability.

The output includes `processing_log.csv`, `channel_usage.csv`, `build_metadata.json`, `validation_summary.json`, `validation_files.csv`, `dataset_metadata.json` and the candidate CSV files. Source hashes and output hashes permit cross-checking.

## Release status

This guide describes the reproducible candidate build that was subsequently published as [MORED v2.0](https://doi.org/10.5281/zenodo.25136506). The repository includes only scripts, aggregate validation artifacts and documentation, not a redistributed copy of the household time-series. The owner subsequently confirmed release permission and selected CC BY 4.0 for the curated data. See [release information](release-v2.0.md); the exact verified archives are now publicly deposited on Zenodo. Build snapshots preserve historical preauthorization status. The article's DOI ([10.3390/en13246737](https://doi.org/10.3390/en13246737)) is not a dataset DOI.

## Verified candidate build (2026-12-12)

A complete build from the checksum-matched surviving published files and an independent read-back validation passed. 54 measurement CSVs and all 9 event CSVs are retained; 11 measurement CSVs are held and 25 legacy YAMLs are not copied. The candidate contains 44,778,252 measurement rows (8,553,460 WP, 36,224,792 WPILGT) and 5,219,784 event records. Sixty exact duplicates were removed and 25,173 retained measurement rows have quality flags. In 2,197,861 event records at least one label refers to a held channel. These are not valid substitutes for the absent measurements. The actual candidate has 10 WP mains files, 7 WPILGT mains files and 37 appliance files; 29 appliance/mains pairs are screening candidates, not calibrated ground truth.

See the [validation summary](../metadata/curated/validation_summary.json), [per-file validation](../metadata/curated/validation_files.csv), [processing log](../metadata/curated/processing_log.csv), [dataset metadata](../metadata/curated/dataset_metadata.json) and [build metadata](../metadata/curated/build_metadata.json). The exact input inventory snapshot hash in build metadata refers to the previous copy with identical paths, sizes, checksums and URLs; only the later repository inventory's verification-status column differs. The seven curation and recovery unit tests passed. No raw household records were committed to GitHub.

The [separate voltage recovery extension](voltage-recovery.md) provides optional estimates and retains original source values for eight held non-duplicate channels, plus an APT9 overlay. It is not part of the conservative core, and the original power values for held channels remain unverified.
