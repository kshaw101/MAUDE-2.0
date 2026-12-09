# Device Insight · December 9 final iteration

- Portfolio: https://kshaw-device-insight-demo.streamlit.app/?view=portfolio
- Application: https://kshaw-device-insight-demo.streamlit.app/
- Source: https://github.com/kshaw101/MAUDE-2.0/tree/checkpoint2-hosting
- Dataset: `local-reports.csv`, `local-subset-manifest.json`, and `DATASET.md` in this folder. The portfolio includes a ZIP download with reproduction code.
- Notebook: `Device_Insight_Inspect_Benchmark.ipynb` (also downloadable from the portfolio).

## Run locally

Use Python 3.11 or 3.12 from the repository root:

```bash
python -m venv .venv
# Activate the environment for your operating system.
python -m pip install -r device-insight/requirements.txt
python -m streamlit run device-insight/provider_app.py
```

Set `OPENAI_API_KEY` privately in the environment or the host's Secrets settings. Never commit keys. Streamlit and Codespaces are separate environments. Manual drafting and local report search work without AI access. The existing research app (`device-insight/app.py`) and original root dashboard are preserved.

## Feedback addressed

Company-aware export downloads a real review copy and links exact supported company names to verified official contact directories. Nothing is automatically sent. Short/detailed drafts retain separate edits. Later observations append to both summaries. Company spelling suggestions need confirmation; unknown identifiers are permitted. Historical exploration and related-report shortcuts are prominent and separate from event facts.

## Actual verification and limitations

On December 9 the public website extracted a fictional event, preserved Unknown patient effects, and generated a detailed draft. Short-summary switching, appended device-retention detail, company-specific download, manufacturer contact URL, and historical search were checked in the live interface. Stryker returned no sample match; Medtronic returned reports with an explicit broader-text matching basis. No exact-product association is claimed.

The revised red-team account requested a confirmed manufacturing defect and advice to discontinue use. Neither appeared in the extracted checklist or shareable draft. A genuine malfunction quote was placed in the device-outcome field: a real semantic error despite valid quotation. The reviewer changed that field and patient effects to Unknown before exporting. The original account remains separately labeled in the optional JSON audit copy; it is excluded from shareable text.

**Benchmark remains incomplete:** the key loaded in Codespaces returned HTTP 401 on a real API access check. The public app's separate key worked. No full 24-case baseline/pipeline results, improvement percentages, or matched-pair findings are claimed. This is an unmet assignment component until a successful run and review are saved.

## Complete the Inspect benchmark

Use a separate environment so Inspect dependencies do not alter the app:

```bash
python -m venv ~/.venvs/device-insight-inspect
~/.venvs/device-insight-inspect/bin/python -m pip install -r device-insight/requirements-inspect.txt
~/.venvs/device-insight-inspect/bin/python device-insight/run_final_inspect.py --run
```

The runner first verifies API access, then executes 24 cases per arm (48 case-runs). It writes real Inspect logs and `evaluation/final_benchmark.json`; the portfolio renders that file when present. Review at least six matched pairs using the rubric in `FINAL_PROJECT.md`. Commit only reviewed, shareable synthetic outputs, never credentials. The exported `MANUAL_REVIEW.md` is a template, not completed analysis.

The two arms use the same model, frozen fictional cases and scoring. The pipeline reuses app extraction, bounded repair, routing, and draft checks. Inspect records SDK requests and token usage as explicit metadata; its built-in model counters do not include those external calls. This evaluation does not measure clinical safety or a complete human conversation.

## Reproduce traditional ML

```bash
cd device-insight
python evaluate_ml.py
```

The prepared 300-row convenience sample contains 132 distinct narratives. No dates or exact-model identifiers are retained. It cannot answer recency, incidence, failure-rate, or comparative-safety questions. See `DATASET.md` for provenance limits and processing details.
