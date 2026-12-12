# Dataset discovery and archival publication

## Primary archival record

The two v2.0 ZIP files and SHA256SUMS.txt were published as a **Dataset** in [Zenodo](https://zenodo.org/records/25136506) on 2026-12-12, CC BY 4.0. Version DOI: [10.5281/zenodo.25136506](https://doi.org/10.5281/zenodo.25136506); all-versions DOI: [10.5281/zenodo.25136505](https://doi.org/10.5281/zenodo.25136505). The journal article DOI (10.3390/en13246737) is explicitly linked as `IsDescribedBy`, and cited as the primary scientific reference. Citation instructions request both identifiers where v2.0 is used. Zenodo's record provides an OpenAIRE discovery link; independent indexing has not been verified.

## Discovery follow-up

- Google Dataset Search: landing page already carries [schema.org Dataset JSON-LD](../metadata/dataset.jsonld) and the matching HTML block. The version-specific DOI, description, license and direct file distribution links are included for the curated release only. Follow [Google documentation](https://developers.google.com/search/docs/appearance/structured-data/dataset); validate and request reindexing. Indexing is not guaranteed.
- [Awesome Public Datasets](https://github.com/awesomedata/apd-core/blob/master/core/Energy/MORED.yml): existing Energy entry lists v1.3 and Apache License. Once the new DOI resolves, submit a focused metadata update through its [contribution repository](https://github.com/awesomedata/apd-core). Correct the version, link, scope, license (v2.0 only) and data quality; do not claim the historical data was licensed CC BY.
- GitHub: the archived DOI is attached to README and CFF (paper remains preferred citation); create a v2.0 tag/release with the DOI and archive checksums, and use focused topics such as `nilm`, `energy-disaggregation`, `electricity-consumption`, `timeseries`, `research-data`, `morocco`.
- Secondary mirrors: consider Kaggle or Hugging Face Datasets only after DOI issuance, retain attribution, version, caveats and license, and link back to the canonical archive. Avoid independent versions with divergent measurements.

Status: Zenodo published, GitHub metadata updated in the release pull request, external catalogue update and search indexing pending. ILS remains a separate, historical and unaudited resource.
