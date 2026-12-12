# MORED — Moroccan Buildings' Electricity Consumption Dataset

<p align="center">
  <img src="LogoX-02.png" width="150" alt="MORED"/> <img src="TICLab.png" width="180" alt="TICLab"/> <img src="UIR_logo.jpg" width="100" alt="International University of Rabat"/>
  <img src="Header1.jpg" alt="MORED project banner"/>
</p>

[Project website](https://moredataset.github.io/MORED/) · [Dataset paper](https://doi.org/10.3390/en13246737) · [Report a data issue](https://github.com/MOREDataset/MORED/issues)

Measured electricity consumption data from Moroccan premises, including whole-premises time series, appliance-level ground-truth measurements and labeled individual-load electrical signatures for energy disaggregation, appliance recognition and energy analytics.

MORED was developed at TICLab, International University of Rabat (UIR), within the PVBuild project. The dataset includes measurements from different socioeconomic and residential settings in Morocco, with additional individual-load measurements from laboratory and industrial equipment. See the [2020 paper](https://doi.org/10.3390/en13246737) for the collection methodology and original data description.

[Watch the MORED project video](https://youtu.be/KgUv0k4LbCA).

## Dataset at a glance

| Component | Measurements described in the paper | Nominal sampling | Current download inventory |
| --- | --- | --- | --- |
| WP | Whole-premises voltage and active power | 5 s or 10 s | 12 premises entries |
| WPILGT | Whole-premises and individual-load voltage and active power; appliance on/off events | 5 s | 10 premises entries; premises 9 lacks whole-premises data according to the website |
| ILS | Current and voltage waveforms; derived current, voltage, active and reactive power; operating-state labels | 50 kHz waveforms; 4 Hz features | One combined download; the 2020 paper describes 37 classes and 52 loads |

The low-frequency WP and WPILGT release has been audited from downloaded source bytes: 65 measurement CSVs, 9 event CSVs and 25 YAML records. See the [quality assurance report](docs/quality-assurance.md) for observed sampling, coverage and channel-specific caveats. These entries are not a validated count of distinct households. ILS measurements remain unverified. The paper describes CSV measurements and event labels, YAML NILM metadata and TDMS for original signature recordings.

## MORED v2.0 curated low-frequency release

The project owner authorized the curated v2.0 release under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). **Published 12 December 2026:** [Zenodo record](https://zenodo.org/records/25136506) · [Version DOI: 10.5281/zenodo.25136506](https://doi.org/10.5281/zenodo.25136506). Download the conservative core first; add the voltage extension only if required for exploratory analysis. The [reproducible guide](docs/curated-candidate.md) remains available.

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25136506.svg)](https://doi.org/10.5281/zenodo.25136506)

- [MORED-v2.0-core.zip (309.6 MB)](https://zenodo.org/records/25136506/files/MORED-v2.0-core.zip?download=1)
- [MORED-v2.0-voltage-extension.zip (65.6 MB)](https://zenodo.org/records/25136506/files/MORED-v2.0-voltage-extension.zip?download=1)
- [SHA256SUMS.txt](https://zenodo.org/records/25136506/files/SHA256SUMS.txt?download=1)

| Package | Scope | Rows |
| --- | --- | ---: |
| Conservative core | 54 measurement CSVs, including 17 mains and 37 appliance channels; no estimated voltage | 44,778,252 measurements; 5,219,784 event rows |
| Optional voltage extension | Eight held nonduplicate channels plus an APT9 overlay; estimates explicitly marked | 7,714,866 additional source rows; 8,832 overlay rows already in core |

The extension is exploratory, not verified active-power ground truth. See [release information](docs/release-v2.0.md), [voltage methodology](docs/voltage-recovery.md), and [changelog](CHANGELOG.md). ILS is not included in v2.0 and remains available via the legacy link below.

## Download historical data

The lists below retain the existing download destinations from the [official website](https://moredataset.github.io/MORED/). The WP/WPILGT file contents have been verified against their source checksums; ILS remains unaudited. If a link fails, please [report it](https://github.com/MOREDataset/MORED/issues).

### Whole premises and individual-load ground truth (WPILGT)

- [Premises 1](https://drive.google.com/drive/folders/1zWr04V7ep8GxawXsVvhh4MdIZwq5X_d7?usp=sharing)
- [Premises 2](https://drive.google.com/drive/folders/1KqjpGxbDYH_Qa24in1cXaFyihwhUl5y7?usp=sharing)
- [Premises 3](https://drive.google.com/drive/folders/1HaGMTDxbNj6zcs-ZGN06uXtWrteH0rGk?usp=sharing)
- [Premises 4](https://drive.google.com/drive/folders/1VRsbqt2ho62IFW1PAfGASWvWEomfM12l?usp=sharing)
- [Premises 5](https://drive.google.com/drive/folders/1jfJSoQrNkPHKF08UhJvUbn33A0cPpByF?usp=sharing)
- [Premises 6](https://drive.google.com/drive/folders/1KSk8HO0wgxMvQxkfyY1Pf7NlRbnUSyvb?usp=sharing)
- [Premises 7](https://drive.google.com/drive/folders/14N0al7aUt3pxcO_GbM8CXc27DAAL0xEX?usp=sharing)
- [Premises 8](https://drive.google.com/drive/folders/1HMDZo8jD5cImA-7X6zui0o0Mv12F3fvK?usp=sharing)
- [Premises 9](https://drive.google.com/drive/folders/14Ymk9jJTxjX4IzzKSJQ1AgL8oNwUi_Sq?usp=sharing) — Whole-premises data reported unavailable
- [Premises 10](https://drive.google.com/drive/folders/12qkV7gFXmj6anjVuyd5BFbtsfhv2rmyH?usp=sharing)
- [Metadata](https://drive.google.com/drive/folders/1ylZD7F0xMY5DZSpDUPNXyx-cZSdbE43e?usp=sharing)

### Whole premises (WP)

- [Premises 1](https://drive.google.com/file/d/1V9t0CF1re0DFHXqDDa9hba87DNaB3Nvm/view?usp=sharing)
- [Premises 2](https://drive.google.com/file/d/1Th8jFVNpv2K-81KezYgHJSmvq93jNl7i/view?usp=sharing)
- [Premises 3](https://drive.google.com/file/d/1H8_IHfaVBkwfahQpqUzlHbbPLfDBMmhN/view?usp=sharing)
- [Premises 4](https://drive.google.com/file/d/1niSxTd3dfrNKo9w4-S41XtU1_bF-br73/view?usp=sharing)
- [Premises 5](https://drive.google.com/file/d/1J1Eu2VfMRNQKxOlRmF3FY6Z_ZjHcW5TW/view?usp=sharing)
- [Premises 6](https://drive.google.com/file/d/1ept4Kbbei_czsGdMwCbg59bS2biBlhlx/view?usp=sharing)
- [Premises 7](https://drive.google.com/file/d/17QD-xWMORwvNKV6gZhhFSOymRbuPCx5R/view?usp=sharing)
- [Premises 8](https://drive.google.com/file/d/1OC9vEv-bknnaEzVSKxMKhagrsUBfNVAh/view?usp=sharing)
- [Premises 9](https://drive.google.com/file/d/13PsJ0eR-CJHnPUkQAdVzD6jerjuLaGrW/view?usp=sharing)
- [Premises 10](https://drive.google.com/file/d/14kHxrpSHk8_m8k1eRTfmNBi9pzPEmS6r/view?usp=sharing)
- [Premises 11](https://drive.google.com/file/d/1U-MKHjauD9IJUVv_a0-WZQFkVJ9AfSTV/view?usp=sharing)
- [Premises 12](https://drive.google.com/file/d/1YTTLcsexpEEOlo7QShtRXe2qUbBPGBFB/view?usp=sharing)
- [Metadata](https://drive.google.com/drive/folders/17HL1gYyvW8oO2wiG5mDLct3lFGZcXune?usp=sharing)

### Individual-load signatures (ILS)

- [Combined signature data](https://uirabat-my.sharepoint.com/:f:/g/personal/aymane_ahajjam_uir_ac_ma/ErK9uq8SD11IgljlnxX61LoBVzUZwLd_lqgfWdAaCCGcCA?e=iQJZyC) (nominal sampling rates per paper: 50 kHz and 4 Hz)

A machine-readable list of downloads is in [metadata/downloads.csv](metadata/downloads.csv). All 99 published WP/WPILGT files matched their source size and MD5. The [QA report](docs/quality-assurance.md) and [premises summary](metadata/qa/premises_summary.csv) cover 54,297,817 measurement rows and 5,219,784 event rows. **Important:** avoid using the ambiguous Premises 9 TV/refrigerator pair as independent ground truth, and review flagged voltage channels before use. The raw data have not been modified; ILS is outside this audit. Consult the [research-use guide](docs/research-use.md) and the [channel-use manifest](metadata/channel_usage.csv) for provisional voltage, power and NILM suitability before selecting training or evaluation data. A [revised curated candidate](docs/curated-candidate.md) and [emonPi-aware voltage recovery extension](docs/voltage-recovery.md) have been built and independently validated. WP APT10 is an exact subset of APT12; do not use both as independent data. P1 washing-machine nominal 230 V suggests power-mode uncertainty. The curated packages are [publicly archived on Zenodo](https://doi.org/10.5281/zenodo.25136506).

The [historical dataset tables](docs/legacy-readme.md) are retained for reference; they are incomplete relative to the current download inventory and their units and classification require reconciliation. See the [data verification guide](docs/data-verification.md).

## Research applications

- Non-intrusive load monitoring (NILM) and appliance-level energy disaggregation.
- Appliance event detection and load signature classification.
- Household load profiling and electricity demand forecasting.
- Cross-dataset transfer learning and evaluation of geographic generalization.

Choose WP for aggregate-demand research, WPILGT for comparing aggregate signals with available appliance ground truth, and ILS for signature-based methods. For reproducible model evaluation, separate premises or physical appliance instances between training and testing where feasible; avoid random splitting of adjacent highly correlated samples. Do not interpret the monitored premises as a representative national sample.

## Getting started

1. Download one relevant subset and its accompanying metadata.
2. Inspect its CSV headers, timestamp conventions, units and gaps before analysis.
3. Run the local inventory helper: `python scripts/inventory.py /path/to/downloads --output inventory.csv`. It records paths, file sizes, SHA-256 checksums and first CSV rows without inferring field semantics.
4. [Follow the Python quick-start guide](docs/quickstart.md) for safe inspection of a CSV file.
5. Consult the methodology in the [paper](https://doi.org/10.3390/en13246737) before converting timestamps or aggregating energy. Do not silently fill missing measurements.

## Citation

Ahajjam, M. A., Bonilla Licea, D., Essayeh, C., Ghogho, M., & Kobbane, A. (2020). MORED: A Moroccan Buildings’ Electricity Consumption Dataset. *Energies, 13*(24), 6737. [doi:10.3390/en13246737](https://doi.org/10.3390/en13246737).

```bibtex
@article{Ahajjam2020MORED,
  author = {Ahajjam, Mohamed Aymane and Bonilla Licea, Daniel and Essayeh, Chaimaa and Ghogho, Mounir and Kobbane, Abdellatif},
  title = "{MORED}: A Moroccan Buildings' Electricity Consumption Dataset",
  journal = {Energies},
  year = {2020},
  volume = {13},
  number = {24},
  pages = {6737},
  doi = {10.3390/en13246737}
}
```

**Please cite the journal paper above in all work using MORED.** For results based on the curated v2.0 dataset, also cite the version-specific archived data:

Ahajjam, M. A., Bonilla Licea, D., Essayeh, C., Ghogho, M., & Kobbane, A. (2026). *MORED v2.0: Moroccan Buildings' Electricity Consumption Dataset (Curated Low-Frequency Measurements)* (Version 2.0) [Dataset]. Zenodo. [doi:10.5281/zenodo.25136506](https://doi.org/10.5281/zenodo.25136506).

The journal DOI identifies the scientific publication; the version DOI identifies the exact dataset files. For all versions use [10.5281/zenodo.25136505](https://doi.org/10.5281/zenodo.25136505); for reproducibility cite the version actually used.

## Licensing and responsible use

The article is published under CC BY 4.0. This does not establish the license for every downloaded data file or repository asset. The new curated v2.0 data use CC BY 4.0 as approved by the dataset owner; the license does not retroactively apply to the historical downloads, ILS, logos, third-party assets or repository code. See [release data license](DATA-LICENSE.md). Confirm applicable terms before redistribution of historical files. Treat household-level data responsibly and do not attempt to identify participants.

## Acknowledgments

We thank the participating households, TICLab at the International University of Rabat, and the PVBuild project team. Collection was supported by USAID; the article also acknowledges IRESEN support through MORESOLAR. See the publication for funding and author contributions.
