# Dataset discovery and archival publication

## Primary archival record

Deposit the two v2.0 ZIP files and SHA256SUMS.txt as a **Dataset** in [Zenodo](https://zenodo.org/), under CC BY 4.0. Use the title `MORED v2.0: Moroccan Buildings’ Electricity Consumption Dataset (Curated Low-Frequency Measurements)`. Credit the five paper authors in CITATION.cff (dataset creator attribution based on the original article). Use version 2.0, Morocco, NILM, appliance recognition, load disaggregation, electricity consumption and time series. Relate the paper DOI `10.3390/en13246737` as the documented methodology, not as the dataset DOI. The archive is 2020–2021 measurements; deposit publication date is separate. Zenodo supports [versioned records](https://help.zenodo.org/docs/deposit/about-records/) and [DOI reservation](https://help.zenodo.org/docs/deposit/describe-records/reserve-doi/). Do not assign a DOI before reservation/publishing.

## Discovery follow-up

- Google Dataset Search: landing page already carries [schema.org Dataset JSON-LD](../metadata/dataset.jsonld) and the matching HTML block. After archival publication, add the dataset DOI, version-specific description, license and direct file distribution links without licensing historical ILS by implication. Follow [Google documentation](https://developers.google.com/search/docs/appearance/structured-data/dataset); validate and request reindexing. Indexing is not guaranteed.
- [Awesome Public Datasets](https://github.com/awesomedata/apd-core/blob/master/core/Energy/MORED.yml): existing Energy entry lists v1.3 and Apache License. Once the new DOI resolves, submit a focused metadata update through its [contribution repository](https://github.com/awesomedata/apd-core). Correct the version, link, scope, license (v2.0 only) and data quality; do not claim the historical data was licensed CC BY.
- GitHub: attach the archived DOI to the README and CFF, create a v2.0 tag/release with the DOI and archive checksums, and use focused topics such as `nilm`, `energy-disaggregation`, `electricity-consumption`, `timeseries`, `research-data`, `morocco`.
- Secondary mirrors: consider Kaggle or Hugging Face Datasets only after DOI issuance, retain attribution, version, caveats and license, and link back to the canonical archive. Avoid independent versions with divergent measurements.

Status: deposit prepared, external listings not yet updated. ILS remains a separate, historical and unaudited resource.
