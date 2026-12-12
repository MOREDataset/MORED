# MORED low-frequency data quality audit

## Scope and provenance (2026-12-12)

The complete published Google Drive WP and WPILGT inventory was downloaded through the Drive connector; all 99 original files matched their previously recorded byte counts and MD5 checksums (1,841,461,818 bytes). The [file inventory](../metadata/file_inventory.csv) identifies each source. ILS remains outside this audit; the paper describes 50 kHz waveforms and 4 Hz features, not independently verified here. No original files, labels, or permissions were changed. The two components' premises identifiers do not establish a count of unique households.

| Component | Measurement CSVs | Measurement rows | Event CSVs | Event rows | YAML |
| --- | ---: | ---: | ---: | ---: | ---: |
| WP | 12 | 10,125,260 | 0 | 0 | 14 |
| WPILGT | 53 | 44,172,557 | 9 | 5,219,784 | 11 |
| Total | 65 | 54,297,817 | 9 | 5,219,784 | 25 |

All 74 CSVs were read and all 25 YAMLs parsed. All 59,517,601 CSV timestamps parsed using the two observed formats; no backward steps or conflicting duplicate measurement timestamps were detected. This is structural and empirical QA, not independent certification of sensor calibration, label truth, complete planned deployment coverage, or redistribution rights.

## Key findings and interpretation

| Priority | Evidence | Recommended treatment |
| --- | --- | --- |
| High | WPILGT Premises 9 TV.csv and Refrigerator.csv are byte-for-byte identical (232,401 rows each, 6,707,937 bytes each; MD5 fb0938de2d720f17c4c727957de2519e). | Treat both as ambiguous appliance ground truth until original acquisition files identify the correct channel. Do not train/evaluate on both. |
| High | Vrms equals real_power exactly in 1,249,758/1,261,765 (99.05%) WPILGT P3 Mains rows, 914,959/924,050 (99.02%) P7 Refrigerator rows, and 1,146,763/1,160,482 (98.82%) P10 Refrigerator rows. | Strong evidence of corrupted/duplicated voltage columns; do not use these voltage channels for voltage research. Verify which column is correct against the original data; do not infer a corrected voltage. |
| High | WPILGT P8 TV has zero Vrms in all 1,583,347 rows, while active power is positive in all; P3 Refrigerator has 891,957 zero-voltage rows (891,956 with positive power). | Flag voltage as suspect; independent verification is required before using active power for quantitative purposes. |
| High | WP APT6 has 2,056 negative Vrms and 1,036 negative active-power values; minimum reported Vrms is -533.07585. WP APT9 has 8,833 non-finite/missing Vrms and 9,071 non-finite/missing active-power values. | Mask invalid values in a separate derived product only, retain raw records, inspect original instruments. Negative active power is a review flag rather than automatic rejection. |
| Medium | WPILGT P4 Mains and WP APT7 have 598,607 and 128,405 respectively positive Vrms readings outside the diagnostic 180–260 V range. | Review voltage measurement or processing. This range is an explicitly chosen screening heuristic, not an instrument limit or regulatory claim. |
| Medium | WP APT8 repeats 60 exactly identical rows; no conflicting timestamps. | Deduplicate exact rows only in derived data; preserve source. |
| Medium | WPILGT P10 TV uses DD-Mon-YYYY HH:MM:SS.sss (all 542,591 rows), unlike DD/MM/YYYY HH:MM:SS elsewhere. | Support the explicit alternate format; no source timestamp changes. |
| Medium | WP dataset.yaml declares 10 buildings, but 12 premise folders exist; WPILGT declares 6, but 10 exist. All 12 WP building YAMLs reference Premises_N.csv instead of published APTN.csv. WPILGT has 4 filename mismatches and P1 Hair_dryer.csv lacks a matching meter filename. | Update a versioned metadata copy or manifest after mapping review; do not overwrite original metadata. |
| Medium | WPILGT P7 lacks Events.csv and building7.yaml, despite five measurement CSVs. P9 has no Mains.csv, consistent with source metadata. | Do not treat P7 as labeled event ground truth; do not use P9 for aggregate-to-appliance disaggregation. |

Across the measurement CSVs, 7 WP and 49 WPILGT series have a modal 5 s interval; 5 WP and 4 WPILGT series have a modal 10 s interval. The four WPILGT 10 s files are P4 Blender, P6 Dish_washer, P8 Refrigerator and P9 GarageLights. All unique measurement timestamps lie on their file's observed modal grid. Within each file's first-to-last observed timestamp, grid coverage is 94.96–99.99% (WP) and 74.11–99.30% (WPILGT); 20 of 65 measurement files have coverage below 95%. Lowest coverage is P10 Washing_machine (74.11%); longest adjacent gap is P2 Mains (763,515 seconds, about 8.84 days). Coverage does not include unrecorded periods before or after the observed span.

WP dates span 2020-04-18 to 2021-09-18; WPILGT measurements span 2020-05-31 to 2021-07-09. Both dataset YAML files declare GMT+01:00, but clock basis and DST handling could not be independently confirmed. Analysis preserves naive timestamps. The [methodology paper](https://doi.org/10.3390/en13246737) is the reference for measurement semantics.

## Ground-truth alignment

All nine event files have columns Timestamps and Labels; event strings may contain multiple whitespace-separated appliance names. All 5,219,784 event rows have valid timestamps, nonblank labels and no exact duplicates. Normalization of repeated whitespace affects 224,053 rows. Across 40 premises/label pairs, all 6,192,100 appliance label occurrences (one row can contain multiple labels) match a measurement timestamp in the corresponding appliance file. This confirms referential alignment, not physical on/off correctness.

The [mains alignment table](../metadata/qa/mains_alignment.csv) gives exact intersection counts of unique appliance and mains timestamps; some channels have materially different durations or gaps (e.g., P4 Washing_machine: 77.72% of appliance timestamps present in mains). Join using timestamps, never row position. Unmonitored loads mean mains need not equal the sum of the measured appliances; no residual or energy reconciliation was performed.

## Reproduce

Download the sources using the inventory and arrange paths as `WP/Premises 1/APT1.csv`, `WPILGT/Premises 1/Mains.csv`, and `WP/Metadata/dataset.yaml` (analogous paths for other files). The input is read-only. Use Python 3.12 with pandas 2.2.3, NumPy and PyYAML 6.0.3. Write output outside the raw directory.

```sh
python -m pip install pandas numpy pyyaml
python scripts/audit_wp_wpilgt.py /path/to/data --inventory metadata/file_inventory.csv --output /path/to/qa
python scripts/audit_metadata.py /path/to/data /path/to/qa/metadata_consistency.csv
python scripts/summarize_qa.py /path/to/qa
python scripts/audit_voltage_review.py /path/to/data /path/to/qa
```

The earlier [explicit-profile QA tool](../scripts/qa_timeseries.py) is available for custom checks; its original profile only covers WP/APT1.

| Evidence | Description |
| --- | --- |
| [file_qa.csv](../metadata/qa/file_qa.csv) | File checksums, schemas, rows, gap and voltage/power diagnostics. |
| [premises_summary.csv](../metadata/qa/premises_summary.csv) | Published premises-level coverage and sample interval summary. |
| [mains_alignment.csv](../metadata/qa/mains_alignment.csv) | Exact timestamp intersection, per appliance. |
| [event_label_alignment.csv](../metadata/qa/event_label_alignment.csv) | Per-label occurrence and timestamp matching counts. |
| [yaml_qa.csv](../metadata/qa/yaml_qa.csv) | YAML parse and top-level keys. |
| [metadata_consistency.csv](../metadata/qa/metadata_consistency.csv) | Declared counts and filename checks; folder/case spelling is not tested. |
| [voltage_review.csv](../metadata/qa/voltage_review.csv) | Targeted numerical equality check on channels with identified voltage anomalies. |
| [QA summary notebook](../notebooks/qa_summary.ipynb) | Inspect aggregate outputs without raw files. |

No automatic cleaning, deduplication, gap filling, timezone conversion, or voltage reconstruction was applied. A future curated product should be separately versioned with per-channel quality flags and documented exclusions, after consultation with the original data owners. ILS is maintained as an independent high-frequency resource; it is not included in the verified counts.
