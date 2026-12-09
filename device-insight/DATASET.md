# Device Insight dataset and reproduction

The shareable prepared file is `local-reports.csv`: 300 records, with columns report_id, device, manufacturer, event_type, narrative. There are 132 distinct narratives. `event_type` is a placeholder indicating it was not loaded, not a measured event classification. Exact model/UDI and dates are unavailable.

Intended upstream source: FDA MAUDE downloadable medical device reporting files. See https://www.fda.gov/medical-devices/mandatory-reporting-requirements-manufacturers-importers-and-device-user-facilities/about-manufacturer-and-user-facility-device-experience-maude-database and its MDR Data Files link. The local inputs were named `device2025.zip` and `foitext2025.zip`. Their provenance and correspondence to current FDA archives have not been independently verified; the prepared subset must not be described as verified or current FDA data.

`prepare_local_subset.py` joins on MDR_REPORT_KEY, reads the first 15,000 eligible device metadata records and up to 100,000 narrative rows, keeps the first eligible narrative per report, skips malformed/overlong rows, and stops at 300 joins. `local-subset-manifest.json` records the actual scan limits and counts. Repeated narratives and this order-dependent convenience selection limit generalization. Additional narratives and devices per report are omitted. Counts do not establish failure rates, causation, or comparative safety.

To reproduce traditional ML from the included prepared CSV (no API key needed):

```
python -m pip install -r requirements.txt
python evaluate_ml.py
```

The script must be run with `core.py` and `provider_data.py` in the same folder. It fits TF-IDF word and word-pair features and K-Means with K=5, random seed 42, n_init=10. `evaluation/ml_results.json` contains the measured reference results: 4,027 features and cosine silhouette 0.447823. These measure text clusters, not medical validity. Python/package differences can affect numerical reproduction. To rebuild the join, obtain and verify the original archives separately, put them in repository `data/530Final/`, and run `python device-insight/prepare_local_subset.py` from the repository root.

The 24 fictional benchmark scenarios are a separate dataset in `benchmark_cases.py`. They test documentation behavior, not historical retrieval quality. They contain no real patient records. See FINAL_PROJECT.md and the Inspect notebook for baseline, criteria, commands, and limitations. No patient-entered drafts or API keys belong in either dataset.
