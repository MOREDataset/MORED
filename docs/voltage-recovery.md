# emonPi 1-aware voltage recovery and overlap audit

## Instrument evidence

The [MORED paper, section 3.2](https://doi.org/10.3390/en13246737) identifies the original emonPi with an AC–AC voltage adapter and synchronized clocks for meters in a premises. The [legacy emonPi technical overview](https://docs.openenergymonitor.org/emonpi/technical.html) identifies its 10-bit ADC, CT inputs and AC–AC adapter. The [discrete-sampling firmware](https://github.com/openenergymonitor/emonpi/blob/master/Atmega328/emonPi_RFM69CW_RF12Demo_DiscreteSampling/emonPi_RFM69CW_RF12Demo_DiscreteSampling.ino) (examined blob bc386d863040084303035fc244b76445b4d536ca, lines 73–74 and 261–287) calculates active power and measured RMS voltage when AC is detected. In its no-AC mode it uses nominal voltage (230 V EU, 110 V US) with RMS current to estimate apparent power. The installed firmware version and actual mode per record are not known. The [EmonLib implementation](https://github.com/openenergymonitor/EmonLib/blob/master/EmonLib.cpp) calculates real power from the voltage-current cross-product; replacing a logged voltage cannot reconstruct true active power without the original waveform and phase information.

P1 Washing_machine has exactly 230 V in 423,091 of 423,100 rows; the remainder are zero. The P9 duplicate pair is entirely 230 V. This is consistent with nominal-voltage operation, not proof of the actual firmware mode. Exclude these readings as measured voltage and treat recorded power provenance as uncertain.

## Partial duplicate check

A five-minute timestamp-aligned screen of all 65 measurement files identified two pairs for full-record comparison (minimum 100 sampled matches and at least 20% equality among overlapping sampled rows). All 1,339,837 APT10 observations match APT12 exactly on timestamp, voltage and power; APT12 has 1,425,826 rows. Retain APT12, not APT10, in the conservative candidate. This does not establish the household identity; do not split the two between train and test. P9 TV and Refrigerator match in all 232,401 rows and remain excluded because appliance identity is ambiguous. The screen does not prove absence of short or shifted duplicates.

## Empirical voltage-recovery validation

For WPILGT, screen candidate voltage readings to 180–260 V (diagnostic range, not device/regulatory limits); exclude voltage equal to power in affected duplicated-column channels, and exclude channels recording at least 99% exactly 230 V. Only non-held contemporaneous meters in the same published premises are donors; no cross-household transfer. Estimate the median across donors exactly aligned by timestamp. The first 70% of elapsed duration is used for the target-minus-donor median calibration offset and constant-voltage baseline; final 30% is held out. At least 100 matched valid observations in each period are required. Among 43 non-held channels with valid holdout comparisons, the median per-channel offset-corrected MAE was 1.19 V versus 2.50 V for each channel's training median constant baseline; 40/43 improved. This is empirical evidence that household voltage varies and peer measurements generally help; shared premises may have distinct phases, calibration and wiring.

P3 Refrigerator had 213,001 plausible held-out target observations with offset-corrected MAE 1.24 V (constant median baseline 8.72 V) and training offset -3.97 V. The method can estimate 870,156 invalid readings with an exact contemporaneous donor. Other held target channels either fail useful holdout accuracy (P3/P4 mains, P10 refrigerator) or lack sufficient measured target voltage (P1 washing machine, P7 refrigerator, P8 TV). Their uncalibrated peer median is offered only as an exploratory household voltage proxy, not an independently validated appliance/mains estimate.

For WP there is no independently identified concurrent donor. A separate bounded interpolation test masks valid observations in the final 30% of each series, using observed eligible gap lengths and at most 5,000 randomly selected blocks per length (seed 42), comparing against the first 70% median. Short gaps are filled only if both adjacent readings are plausible and all timestamps are regular with a maximum 120 s enclosing interval. APT9 can estimate 8,832 of 8,833 missing voltage rows; simulated gap MAE 0.32 V (constant 2.47 V). APT7 has only 523 short-gap rows eligible, simulated MAE 0.49 V (constant 8.14 V); most invalid values remain unresolved and its recorded power remains held. APT6's 2,056 negative voltages form one long gap and are not interpolated.

## Product structure

- Conservative core: revised hold policy excludes 11 measurement files, including APT10 and P1 Washing_machine. No voltage estimates in core. Raw source files remain unmodified.
- Optional voltage extension: eight held non-duplicate channels retain all original rows and power as reported, plus separate estimated voltage and method fields. APT9 has a sparse overlay of estimated missing-voltage rows. This preserves additional source records for exploratory research without representing their power as validated active power. Duplicate P9 files and APT10 are not included in extension.
- Estimate methods: `validated_offset_peer` (P3 refrigerator), `validated_short_gap` (APT7/9; APT7 remains held), `uncalibrated_peer_proxy` (other held WPILGT channels), or `none`. Source voltage and power fields are never overwritten. No estimates for missing active power, no rescaling of recorded power or treating apparent power as real.

## Reproduce

```sh
python scripts/build_usage_manifest.py --qa-dir metadata/qa --inventory metadata/file_inventory.csv --output channel_usage_v1.csv
python scripts/revise_usage_manifest.py channel_usage_v1.csv channel_usage_v2.csv
python scripts/assess_voltage_proxy.py /path/to/raw --manifest channel_usage_v1.csv --output /path/to/recovery_qa
python scripts/assess_short_gaps.py /path/to/raw --output /path/to/recovery_qa/short_gap_validation.csv
python scripts/screen_overlap.py /path/to/raw --manifest channel_usage_v1.csv --output /path/to/recovery_qa/overlap_screen.csv
python scripts/build_voltage_extension.py /path/to/raw --manifest channel_usage_v1.csv --validation /path/to/recovery_qa/voltage_proxy_validation.csv --output /path/to/voltage_extension
python scripts/validate_voltage_extension.py /path/to/raw /path/to/voltage_extension --proxy /path/to/recovery_qa/voltage_proxy_validation.csv --gaps /path/to/recovery_qa/short_gap_validation.csv
```

Use the v2 manifest for the conservative core build. See the [voltage recovery validation tables](../metadata/recovery/) and [revised core guide](curated-candidate.md). Neither the estimates nor the observed signals constitute independently verified power calibration. ILS is not included.

## Verified revision 2 build

Independent read-back validation passed for 63 core CSVs and all nine extension CSVs. The core includes 44,778,252 measurement rows and 5,219,784 event rows. The extension retains a further 7,714,866 original measurement rows in eight held channels plus an 8,832-row APT9 overlay (already present in the core; not additive). In total, 52,493,118 original measurement rows, about 96.7% of the source rows, remain accessible in the two-tier candidate, without counting the duplicate APT10/P9 files or 60 duplicate rows. The 879,511 target-validated estimates include P3 refrigerator and APT7/9; a further 6,209,755 estimates are uncalibrated peer proxies only. Of the P3 refrigerator estimates, 701 fall below the 180 V diagnostic screening threshold (minimum 176.03 V) after the fitted offset; these remain estimates and are reported separately, not clipped. All extension source voltage and power tokens were independently confirmed unchanged.

See [extension manifest](../metadata/recovery/extension_manifest.csv) and [read-back results](../metadata/recovery/extension_validation.csv). Seven unit tests passed.
