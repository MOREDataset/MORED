# Research use and curated-release plan

This guide interprets the [December 2026 low-frequency audit](quality-assurance.md). The [channel-use manifest](../metadata/channel_usage.csv) contains one record for every published measurement CSV (65), including actual source path, checksum, source link, observed sampling and coverage, flags, and a provisional usage status. The original CSV and YAML files are unchanged. ILS is outside this scope.

## Select data for a study

| Use | Recommendation |
| --- | --- |
| Voltage analysis | Start with the 29 screened voltage channels; 25 require row review and 11 are held. Review coverage and measurement provenance even for screened channels. |
| Active-power analysis | 32 screened channels, 22 requiring row review, 11 held. A screened label is not a sensor calibration or independent validation. |
| Aggregate-to-appliance NILM | Of 44 appliance channels, 29 are candidate pairs after row checks and timestamp alignment; 10 are held because the appliance or mains power requires review, and 5 have no mains. Pair only within the same published premises. |
| Event-driven NILM | Use the event-file-available indicator and inspect the [label alignment table](../metadata/qa/event_label_alignment.csv). P7 has no event file. The available labels are timestamp-aligned, not independently verified against appliance states. |

The manifest does not infer a common household identity across WP and WPILGT. Never join on row index, and avoid random train/test splitting of adjacent time samples. For coverage and gaps refer to the detailed [file QA table](../metadata/qa/file_qa.csv).

### Provisional screening policy

- **hold:** source hashes are duplicated across measurement files, the targeted voltage/power comparison has at least 98% numerical equality, or more than 10% of rows have zero voltage or positive voltage outside the diagnostic 180–260 V interval. The revised policy additionally holds APT10 (contained exactly in APT12) and P1 Washing_machine (nominal 230 V, uncertain power mode). Conservatively hold both voltage and active power until their independent provenance is confirmed. This does not assert that active power is necessarily wrong.
- **row_review:** individual values require inspection (missing/nonfinite values, negative voltage, negative active power, positive power with zero voltage, or diagnostic voltage range exceedance as applicable).
- **screened:** no such field-specific flag was detected. Still inspect duplicates, gaps, coverage and appropriate unit/clock assumptions.
- Coverage below 95% and exact duplicate rows are separate flags, not automatic exclusions. The 95%, 98% and 10% thresholds are explicitly chosen screening rules, not regulatory standards, device specifications, or validated thresholds.

The manifest can be regenerated without downloading the data:

```sh
python scripts/build_usage_manifest.py --qa-dir metadata/qa --inventory metadata/file_inventory.csv --output channel_usage_v1.csv
python scripts/revise_usage_manifest.py channel_usage_v1.csv channel_usage.csv
```

## Curated release: proposed workflow

1. **Freeze the historical release.** Preserve source links and MD5 checksums; never overwrite historical data or silently change labels.
2. **Resolve evidence.** Ask the original acquisition team for the two P9 appliance recordings, and original export/logs for P3 mains and refrigerator, P7 refrigerator, P8 TV, P10 refrigerator, P4 mains, WP APT7, and WP APT6. Verify original channel identities, units, timestamps, calibration and whether the apparently duplicated columns arose during export. If source records cannot be recovered, document the uncertainty and exclude held channels from the conservative default curated release rather than inventing measurements.
3. **Reconcile metadata.** Use [filename reconciliation](../metadata/filename_reconciliation.csv) as a review worksheet. Change the declared counts to 12 WP and 10 WPILGT download entries in the curated metadata (not a claim of unique or distinct households). Use the exact published filenames; review proposed WPILGT meter aliases and missing metadata with the owner. Do not invent meter IDs.
4. **Prepare versioned derived files.** Use an ISO 8601 date/time representation with no timezone suffix until the clock basis is confirmed. Remove only exact duplicate rows, preserve legitimate zero power, and encode nonfinite/missing values as missing. Flag negative RMS voltage and inconsistent positive power at zero voltage; do not interpolate gaps, clip voltage or power, or reconstruct corrupted signals. Preserve negative active power with a review flag pending context. Store corrected metadata, QA policy, source hashes, output hashes, row accounting, and a per-file processing log. Keep original event labels and provide any whitespace-normalized labels as a separate derived field.
5. **Validate the candidate.** Re-run checks, verify every transformation against source hashes and row counts, document exclusions, and test mains/appliance timestamp joins and event semantics; investigate residuals only with appropriate units, co-coverage and meter provenance. Do not calculate mains energy across missing intervals.
6. **Confirm rights and publish.** Confirm dataset/asset license, participant consent and coauthor/institutional redistribution permissions, then publish a versioned archive with its own DOI and changelog; link from GitHub Pages and citation metadata. Keep the publication DOI separate from any dataset DOI. No curated data have been published by this guide.

## ILS

Retain the high-frequency ILS link separately. It may be valuable for waveform/signature studies, but it is not covered by this low-frequency audit. A future optional release could prioritize the paper's lower-rate features, subject to verification and rights; no ILS feature files were inspected.

## Evidence and limitations

The [methodology paper](https://doi.org/10.3390/en13246737) describes collection and semantics. The audit establishes current downloaded-file integrity, structural consistency, coverage and flagged anomalies, not provenance or physical truth. The current dataset's licensing and timezone handling remain unconfirmed; this guide deliberately does not alter measurements or public access.

The project owner confirmed that the original pre-export acquisition files are unavailable. The [voltage recovery investigation](voltage-recovery.md) documents validated and exploratory estimates separately; none are included in the conservative core.
