# Data verification and release checklist

Sources: [current dataset website](https://moredataset.github.io/MORED/), [2020 methodology paper](https://doi.org/10.3390/en13246737), [historical repository documentation](legacy-readme.md).

See the completed [WP/WPILGT structural and measurement QA](quality-assurance.md) for 99 checksum-matched files, 59.5 million CSV rows and specific remaining concerns. ILS, independent calibration, release rights and cross-component identity mapping remain outside that verification.

The link inventory records 10 WPILGT premises entries, 12 WP premises entries, two metadata locations and one ILS location. It does not establish file-level availability or a count of unique households.

## Reconcile the data

- Download and verify each archive/location using an unauthenticated session.
- Generate an inventory with `python scripts/inventory.py /path/to/downloads --output inventory.csv`. Review its contents for sensitive information before publishing.
- Resolve the correspondence of premises IDs across components. Verify the neighborhood description for WPILGT premises 7 and absence of aggregate measurements for WPILGT premises 9.
- Derive temporal coverage, actual sample intervals, missing observations and duplicate timestamps; confirm timestamp conventions and timezone.
- Confirm voltage/current/power units, event label definitions, appliance IDs and equipment classes. Determine whether the historical "mean daily consumption (kW)" values represent power or energy; do not convert without supporting evidence.
- Verify that the ILS files match the paper's nominal 50 kHz waveform and 4 Hz feature sampling frequencies.
- Build a data dictionary specifying per-file fields, units, missing-value codes and time representation. Document deviations alongside a regenerated premises-level coverage table.
- Confirm data and asset licenses and participant-consent/redistribution permissions with the relevant rights holders. The paper's CC BY license does not automatically establish the data license.

## Versioned archive and discovery

After verification, deposit the data and documentation together in an appropriate research repository (for example [Zenodo](https://help.zenodo.org/docs/deposit/)). Keep the data DOI distinct from the paper DOI and link both in the README and citation metadata. Create release notes stating the contents and changes; record checksums.

The Pages theme includes Dataset JSON-LD on the homepage. After merging, test the rendered page using [Google's Dataset structured data guidance](https://developers.google.com/search/docs/appearance/structured-data/dataset); indexing is not guaranteed.

Potential dissemination targets: [Awesome NILM](https://github.com/ch-shin/awesome-nilm), [Awesome Public Datasets](https://github.com/awesomedata/awesome-public-datasets), [NILMTK](https://github.com/nilmtk/nilmtk), and [Hugging Face Datasets](https://huggingface.co/docs/hub/datasets-cards). Verify existing listings and relevant contribution rules before submitting.
