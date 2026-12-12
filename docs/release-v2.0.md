# MORED v2.0 — curated low-frequency dataset

Publicly released on Zenodo on 2026-12-12: [10.5281/zenodo.25136506](https://doi.org/10.5281/zenodo.25136506). No data archive is hosted in this GitHub repository.

- [Core](https://zenodo.org/records/25136506/files/MORED-v2.0-core.zip?download=1)
- [Voltage extension](https://zenodo.org/records/25136506/files/MORED-v2.0-voltage-extension.zip?download=1)
- [SHA-256 checksums](https://zenodo.org/records/25136506/files/SHA256SUMS.txt?download=1)

## Attribution and data rights

MORED: A Moroccan Buildings’ Electricity Consumption Dataset. Creators credited in the associated paper: Mohamed Aymane Ahajjam, Daniel Bonilla Licea, Chaimaa Essayeh, Mounir Ghogho and Abdellatif Kobbane. TICLab, International University of Rabat; PVBuild project. The dataset owner confirmed permission for the curated release and selected [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/) for the curated v2.0 data. Attribute the dataset and indicate modifications on reuse. This notice does not change the rights of the historical downloads, article, third-party assets, or repository code. Respect participant privacy; do not attempt re-identification.

Please cite the methodological paper whenever using MORED: Ahajjam et al. (2020), *Energies* 13(24), 6737, https://doi.org/10.3390/en13246737. For research using v2.0, also cite [the version-specific dataset DOI](https://doi.org/10.5281/zenodo.25136506); the [all-versions DOI](https://doi.org/10.5281/zenodo.25136505) points to the latest version. The article DOI is not the dataset DOI.

## Contents and limitations

- **Core:** 54 measurement CSVs (44,778,252 rows), 9 event CSVs (5,219,784 rows), source/processing manifests, QA flags. No voltage estimates. Use for initial screening and research; screening does not prove calibration.
- **Optional voltage extension:** eight held nonduplicate channels with 7,714,866 additional original measurement rows, plus 8,832 APT9 overlay rows already in core. 879,511 target-validated voltage estimates (validation on held-out/simulated gaps, not measured truth at missing times); 6,209,755 uncalibrated household peer proxies. Source voltage and power remain unchanged. Do not use held-channel power as verified active power or overlay as extra observations.
- No ILS waveforms/features. Original download links, including ILS, remain at https://moredataset.github.io/MORED/.
- Timestamps are naive local clock labels; actual UTC offset/DST handling not confirmed. Do not join households across components by numeric ID. APT10 is an exact subset of APT12; P9 refrigerator/TV identity is ambiguous. Event labels have not been independently confirmed against physical states.

The build and validation JSONs included in the archives are unchanged historical candidate snapshots. Their earlier "not published" and rights-pending fields record the build state before the owner's authorization; this notice supplies the v2.0 release terms. This does not overwrite measurement files. Review the full [core guide](https://github.com/MOREDataset/MORED/blob/master/docs/curated-candidate.md), [voltage recovery guide](https://github.com/MOREDataset/MORED/blob/master/docs/voltage-recovery.md), and [research-use guide](https://github.com/MOREDataset/MORED/blob/master/docs/research-use.md).

Repository snapshot for this build: https://github.com/MOREDataset/MORED/commit/39402672680efb8ce812534ef560dfca32eb8716.

## Archive verification

| Filename | Bytes | SHA-256 |
| --- | ---: | --- |
| MORED-v2.0-core.zip | 309553065 | `8be5a7cf30c64d49a4bad28757c4a7d074ec18ef73cc5713a91b55313d7fed8c` |
| MORED-v2.0-voltage-extension.zip | 65569154 | `38e46d0f8ecd20f90b4a5739d285b50f29da9a33e73208a3b1bc51b3774e538a` |

Verify downloaded archives with `sha256sum -c SHA256SUMS.txt` (or equivalent). Both archives passed ZIP CRC verification. The file hashes identify the exact published archives. All three Zenodo MD5 values were compared against the matching local files before publication.
