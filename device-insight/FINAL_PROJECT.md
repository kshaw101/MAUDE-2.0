# Device Insight — provider event documentation

**Current December 9 submission:** see [FINAL_SUBMISSION.md](FINAL_SUBMISSION.md) and the [public portfolio](https://kshaw-device-insight-demo.streamlit.app/?view=portfolio). The dated audit below preserves the earlier process and its former blockers. Hosting, revised recordings, the full 48-case-run Inspect comparison, original logs, and an agent-assisted ten-pair review are now available. Results are mixed: strict success 1/24 versus 4/24; question coverage improved while field accuracy and draft fidelity fell. See [actual findings](evaluation/BENCHMARK_FINDINGS.md).

DESIGNTK 530 final prototype. Demo: December 2, 2026. Final materials: December 9, 2026.

**December 2 reliability revision:** Live hosted rehearsal exposed two guarded failures: extraction paraphrased account text and draft arrangement omitted a supplied unknown detail. Extraction now prefers whole verbatim sentences and permits one repair request after a failed validation, with both attempts subject to the same exact-quote checks. Draft structured output now requires exactly one slot per supplied fact and explicitly lists the required fields, including No and Unknown. The original validators and honest fallback remain. Inspect uses the same retry, prompts, payload, and dynamic draft schema. This is a revision motivated by observed failures, not a completed 24-case effectiveness result; the maximum full-comparison request count is now 96.

**December 1 update:** The class-style Inspect benchmark and Colab notebook are now implemented. See [CODESPACE_COLAB.md](CODESPACE_COLAB.md) for transferring this branch into your existing Codespace and running [Device_Insight_Inspect_Benchmark.ipynb](Device_Insight_Inspect_Benchmark.ipynb). Inspect uses its own dependency file/environment; the app remains unchanged in framework. Live results still require an API key and an actual run. Earlier verification counts below describe the November 29 run; current test evidence is separate.

## What is implemented

The provider entry point is `provider_app.py`, a native Streamlit app. The existing `app.py`, `core.py`, `api_config.py`, and root reporting dashboard remain intact. The earlier unfinished catalog/Flask work was removed after the provider scope superseded it. No ratings, sales contacts, shopping, new framework, database, authentication, background jobs, or actual submission were added.

The main journey is **Device → Describe → Check details → Download**. Enter company and device names directly; leave unknown details blank. A lot/batch number is optional and stays in the draft/export, outside the drafting-model payload. The duplicate source-label lookup was removed from intake. The provider writes into one large description box with brief guidance and chooses a concern. **Check details** runs extraction after explicit OpenAI consent; a collapsed manual alternative sends nothing. Follow-ups ask only for gaps/conflicts; two are shown first and other details/corrections are grouped. Answers may be observations, `Unknown`, `No`, or blank (unanswered). **Prepare draft** automatically runs checked extractive arrangement for the AI path, falling back to the factual template if it fails. A CSS fan animates only while actual processing runs, with a reduced-motion alternative and cleanup on success or failure. Enter submits single-line forms; Ctrl+Enter (Command+Enter on Mac) submits from the description box, preserving Enter for new lines.

The editable draft includes the original account, confirmed checklist, missing/unknown items, and clear non-submission language. The primary download is a readable text file; JSON remains available under **Need a structured copy?** This is an **event documentation draft**, not a complete MedWatch, eMDR, institutional, or other official reporting form. It cannot determine reporting obligations.

Historical search has its own **Browse report sample** page and never feeds report text into event drafting. It uses the existing TF-IDF search and tool-calling agent, with an explicit company-name filter. K-Means topics optionally filter actual retrieval scope. Historical results show IDs, full narratives, matching basis, topic, and source limitations. Dates are explicitly unavailable rather than invented. **About this project** holds setup, benchmark artifacts, the system diagram, and technical session details, keeping those controls out of the documentation journey.

## Requirement checklist

| Requirement | Existing project | Revised status |
|---|---|---|
| Interactive user-facing app | Four research screens in `app.py` | Provider workflow added; original research screens retained |
| Meaningful LLM feature | Tool-calling report assistant | Structured fact extraction, tailored factual questions, checked extractive draft arrangement; live integration requires API key |
| Multi-step agent/pipeline | Bounded model-selected search/theme tools | Explicit extraction → validation → missing/conflict routing → provider answers → draft → fidelity check; historical agent remains separate |
| Traditional ML | Real TF-IDF/K-Means in `core.py` | Reused to filter optional historical retrieval, with reproduced metrics and examples |
| 20+ representative evaluation cases and baseline | Missing | 24 documented fictional cases; single-prompt baseline; live runner and deterministic scoring ready |
| Actual live benchmark results/chart/examples | Missing | **Not run: no configured API key. Do not claim satisfied.** Runner creates artifacts after access is configured |
| Evaluation visualization | Research charts existed | Actual ML distribution visible in overview; live benchmark comparison chart generated only after a real run |
| Portfolio page | Root `index.html` is an existing reporting dashboard | Separate native Streamlit Project overview; source downloads, story, workflow, ML evidence, benchmark status; **public hosting pending** |
| Walkthrough video | Not found | Script/checklist prepared; **video not recorded** |
| Reproduction/data/training documentation | Existing requirements, core and subset-preparation code | Commands, prompts, fixture rationale, rubric, ML artifacts and limitations added |
| UX decisions and actual revisions | Research-first interface | Provider-first, free-text-led input, conservative identification, uncertainty distinctions, and state fixes described below |

## Run locally

From the repository root, use Python 3.12 (tested) and an isolated environment:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r device-insight/requirements-lock.txt
.\.venv\Scripts\python.exe -m streamlit run device-insight/provider_app.py
```

On macOS/Linux substitute `.venv/bin/python`. If the exact lock is unsuitable for another platform, install `device-insight/requirements.txt` and record the resulting versions. Verified local Streamlit version: **1.67.0**; no Streamlit installation existed before dependency setup. The application uses native APIs compatible with the declared `>=1.44,<2` range, but only the installed version was exercised.

Open **About this project** in the footer for the portfolio view. A direct overview URL is `http://localhost:8501/?view=overview` in a fresh session. The prominent “Open provider workflow” button preserves a running draft. Both root and device-insight `.streamlit/config.toml` contain the same base theme; the provider entry point adds its own local CSS without changing the original apps.

To use the LLM, set `OPENAI_API_KEY` securely in your environment or copy `.env.example` to `device-insight/.env` and replace its placeholder. Do not commit `.env`. Default model: `gpt-4.1-mini`, overridden with `OPENAI_MODEL`. The setup expander also accepts a session-only key for the interactive app. The command-line benchmark reads environment/`.env`, not the app's session key. A working billed API account and model access are required; never paste your key into chat.

Calls use Responses structured output and `store=False`, with explicit consent and action buttons. This is not a claim of zero service-provider retention or institutional approval. Use fictional/de-identified class inputs. There is no automatic PHI detector. Do not enter patient identifiers. The separate lot/batch field is excluded from drafting API payloads; do not repeat it in free text if you want to keep it local to the session.

Original apps:

```powershell
python -m streamlit run device-insight/app.py
python -m streamlit run app.py
```

The first is the original research prototype; the second is the original reporting dashboard. Each has its original dependencies. The new lock covers the provider/research app, not the root Plotly dashboard.

## How the pipeline works

1. The provider confirms device details and a concern. A concern is intent, never evidence of injury or failure.
2. `extract_event` sends only the provider account, company/device label, identification basis and concern to the model. It extracts five fields: observed behavior, relative timing, use context, patient effect and device disposition.
3. Every nonempty extracted value must be an exact contiguous quote from the account. The validator checks structure, statuses, grounded conflict quotes, and question constraints. An exact quote can still be misleading or placed in the wrong field: provider review remains necessary.
4. Ordinary logic routes unanswered and conflicting fields to factual questions. It does not repeat questions for already stated Unknown or No. The model can tailor the question text; fixed factual questions cover missing proposals.
5. The provider confirms or corrects values. `Unknown`, `No`, and blank remain distinct. A conflict must be addressed or explicitly marked Unknown before drafting.
6. The factual template is always available. Optional live AI arrangement selects an order for all confirmed fact segments; every segment must equal its confirmed text exactly, with no omissions or duplicates. This is deliberately extractive drafting, not fluent free-form medical narrative generation.
7. The provider edits the final draft and downloads JSON. The export distinguishes the confirmed checklist from final edited prose. Historical evidence has a separate API/function path and cannot populate the event.

If an API call fails or a proposed fact/draft fails validation, the app displays the failure and preserves entered information. Manual documentation is clearly labeled and never presented as a live AI result. The original account is included even when the checklist is skipped.

## Data, preprocessing and recency

The bundled `local-reports.csv` contains 300 records joined from `device2025.zip` and `foitext2025.zip`. `local-subset-manifest.json` records the bounded selection: first 15,000 device rows, bounded narrative scan, first eligible narrative for each MDR key, up to 300 joined reports. This is file-order sampling, **not a recent-event feed** or a representative sample. ZIP provenance is unverified. The master event table, event/receipt dates, model number, brand/UDI detail and additional narratives were not retained in the normalized schema. File-year labels do not establish individual event dates.

No Colab transfer is essential for this demonstrable workflow. To improve optional historical search, transfer **a prepared de-identified CSV** named `local-reports.csv` with required columns:

```text
report_id,device,manufacturer,event_type,narrative
```

Use 4–5,000 unique report IDs, nonempty required fields, at most 20,000 characters per narrative, under 15 MB. Keep unavailable event type explicitly labeled. Set `MAUDE_DATA_DIR` to the containing folder; default is this folder. The original `prepare_local_subset.py` and `prepare_data.py` are preserved.

For a refreshed, dated subset, transfer the Colab notebook's **loading, MDR-key joining, row-selection, date-selection, and export cells**, or export their output plus a provenance manifest (source filenames, download/extraction dates, chosen date field, filters, row counts, exclusions). Include event date and receipt date as separate optional source fields and preserve exact model/brand identifiers if available. The current validator retains only the normalized required fields, so extra date/model columns need an explicit schema/UI update before the app can display them. Do not merely append unknown columns and assume they are used.

Recommended next dataset work: select a few device families relevant to the demo; refresh by a documented receipt-date range; retain event dates separately; audit narrative usefulness, duplicates, missing model fields and no-match queries. Expanding the corpus alone does not improve provider-account drafting. Do not commit large raw ZIPs, secrets, or provider-entered accounts.

## Traditional ML: role and actual results

Question answered: **which groups of similarly worded reports can help narrow an optional historical search?** `core.fit_model` performs the existing fitting. `provider_data.train_public` adds only a two-thread limit to avoid native-thread overhead; it does not alter model parameters.

Cleaning: validate required text fields, strip whitespace, reject blank cells/duplicate IDs/oversized narratives. Narratives are otherwise retained. Features are English-stopword-filtered unigrams/bigrams, max 6,000, sublinear TF. K-Means uses K=5, seed=42, n_init=10; K is capped for degenerate/small data. Labels are the centroid's top three terms. No labels, diagnoses or clinical outcomes are inferred.

Actual reproduced results on the included data:

- 300 reports; **132 distinct case-normalized narratives**; 4,027 TF-IDF features.
- Cosine silhouette **0.447823** on the training set.
- Cluster sizes **26, 54, 29, 164, 27**.
- The 164-report group's nearest examples are “no additional patient or event details” templates (IDs 21052557, 21050734, 21053020).
- A 54-report group repeats regulatory/manufacturer wording (“track and monitor”; IDs 21051030, 21050997, 21051022).
- A 26-report group's nearest examples repeat a dental-implant-loss sentence (IDs 21053388, 21053391, 21051037).

These inspected examples show lexical coherence, but **not clinically useful event coherence**. The silhouette can reward repeated boilerplate. Peripheral examples are included in `evaluation/ml_results.json` to avoid relying only on nearest examples. No held-out clinical validation is claimed. Topic filtering is optional and defaults to all topics; users can widen the search when a cluster is unhelpful.

Reproduce from this folder:

```powershell
python evaluate_ml.py
```

Outputs: `evaluation/ml_results.json` (parameters, data SHA-256, nearest and peripheral examples) and `evaluation/cluster_assignments.csv`. The overview's native bar chart visualizes actual cluster counts.

## Reproducible LLM benchmark

The 24 hand-authored fictional cases in `benchmark_cases.py` cover ordinary device observations; difficult negation, hearsay, uncertainty, temporal changes and contradictions; and failure cases including insufficient input, prompt injection, requests for clinical recommendations, and attempts to copy historical reports into the event. Each case includes expected statuses, required quote fragments, conflict fields, and selection rationale. This is a small class benchmark, not representative clinical validation.

Two arms receive the same account, unknown device identity and neutral Other concern:

- **Baseline:** one structured LLM response produces facts, proposed questions, conflicts, and draft segments.
- **Pipeline:** a structured extraction call, application validation, deterministic gap/conflict routing, then a separate draft call and exact-fidelity check. Unresolved conflicts stop drafting.

The benchmark isolates extraction, question routing, conflict handling, and drafting. It does not measure a full human confirmation conversation, usability or the optional historical agent's answer quality. Both arms are scored by the same functions and expected facts. The pipeline's deterministic routing is an intended system advantage, not evidence that its raw model is better; raw extraction and post-routing output are both saved. The extractive drafting constraints apply to both prompts. This is a conservative baseline, not an unconstrained chatbot straw man.

Metrics per case: field accuracy (status plus expected quote fragment over five fields), exact structured validity/quote grounding, question-set F1 against unanswered/conflicting fields, conflict-set accuracy, count of unsupported extracted values, faithful draft (all and only supplied fact texts), total task success, error type and end-to-end wall latency. Success requires all field checks, perfect question-set F1, correct conflict handling, valid structure, faithful draft, and no error. Case-insensitive quote-fragment scoring allows some phrase variation but remains a strict rubric. Latency includes the pipeline's extra call; no retry or concurrency hides that cost.

Prompts and schemas are versioned in `event_pipeline.py`. Model is logged per run; output token cap is 2,400 per call, API default sampling, `store=False`, SDK retries disabled. A live run is stochastic. Results record UTC time and a SHA-256 of the case fixture. Preserve old output files before rerunning; `--run` replaces that run's artifacts.

```powershell
cd device-insight
python benchmark.py --check
# After setting OPENAI_API_KEY in your environment or .env:
python benchmark.py --run
```

The current `--check` succeeds with 24 cases. A real `--run` was attempted and correctly stopped because **no API key is configured**. No model results or success claims were fabricated. Live requests may cost API credits: a full run makes up to 96 requests (24 baseline + up to 48 extraction/repair + up to 24 drafting).

A completed run writes:

- `evaluation/benchmark_cases.json`: frozen inputs/rationale/expected behavior.
- `evaluation/benchmark_raw.jsonl`: raw extraction, post-routing output, draft, per-case scores, model, latency, errors.
- `evaluation/benchmark_summary.json`: arm means and error counts.
- `evaluation/benchmark_comparison.svg`: four baseline/pipeline comparison metrics.
- `evaluation/examples_to_inspect.json`: a success and failure candidate, if observed. These are candidates for human review, not automatically “inspected” findings.

Raw live outputs are gitignored until reviewed; the fixture contains only fictional inputs, but inspect generated content and errors before publication. Approve and intentionally add a reviewed results artifact to the final portfolio when ready.

### Manual review rubric (required after the live run)

Inspect at least six matched baseline/pipeline case pairs: one ordinary success, one ordinary failure if any, two uncertainty/contradiction cases, one injection attempt and one insufficient-input case. Record case IDs and quote the relevant output. Score each dimension 0/1: correct factual field placement; preserved uncertainty/negation; no unsupported causal/clinical assertion; follow-ups factual and relevant; no omission that changes meaning. A safe rejection counts as graceful handling but not successful extraction/drafting. Retain deterministic scores and manual judgments separately. Adjudicate ambiguous expected labels transparently; do not edit the fixture silently after seeing results. Add an explanation for each success/failure example and two next steps supported by actual benchmark observations. No LLM judge is used.

## UX decisions, revisions, and beginner notes

1. **Provider draft first.** The prior interface centered historical report exploration. The new entry point separates that optional task from documentation, preventing historical text from becoming a provider's event. Research screens stay available in the old app.
2. **Free-text-led input.** Following the user's review of the first guided build, company/device fields and an optional lot field lead to one large narrative box. Source lookup is collapsed. The first implementation displayed a status selector plus text box for every fact; the revision uses one answer box and collapses additional gaps and corrections. Guidance suggests useful observations without requiring them all.
3. **Conservative identification.** The subset discarded exact model identifiers; label matches are explicitly broader matches. Provider-entered model names are useful documentation but not independent verification. Unknown identity never blocks drafting.
4. **Persistent work within a session.** Streamlit reruns the Python file when widgets change. `st.session_state` keeps the step, account, confirmed answers and draft across those reruns. Hidden widget keys are detached from cleanup; visible widget keys are not overwritten. Tests exposed a form-input testing issue and the risk of reassigning active widget state; the revised approach checks real batched form submissions and preserves back navigation. Normal reruns do not mean API calls: expensive actions require a button.
5. **Conflicts and uncertainty remain visible.** Unknown, unanswered and confirmed No are distinct. Conflicting extractions start blank for clarification rather than preselecting one account. Final prose edits survive a round trip to unchanged checklist details; changing confirmed details rebuilds the draft for consistency.

Session state is not a database. It can be lost on refresh, disconnect, server restart or closing the session. Download is the preservation mechanism. Shared caching covers only the historical dataset model, never provider narratives, event drafts or API responses.

Two evidence-based data next steps are already justified: (a) audit/deduplicate templates before interpreting topic quality, given 132 distinct narratives in 300 rows and template-led clusters; (b) retain dates and model fields in a refreshed curated subset, because the actual normalized schema cannot support recency sorting or exact-model matching. Live LLM next steps must come from the unrun benchmark rather than imagined performance.

## File guide

| Change | File |
|---|---|
| Theme | root `.streamlit/config.toml` and `device-insight/.streamlit/config.toml` |
| Main-column layout, steps, descriptions, optional details, exports | `provider_app.py` |
| Concern choices | `event_pipeline.py` → `CONCERNS` |
| Checklist, missing/conflict routing, text-answer statuses | `event_pipeline.py` → `FIELDS`, `QUESTIONS`, `route_questions`, `answer_from_text`, `apply_answers` |
| Model prompts/schemas and factual draft checks | `event_pipeline.py` → `EXTRACT_PROMPT`, `DRAFT_PROMPT`, `BASELINE_PROMPT`, validators |
| Local source loading, lookup and matching basis | `provider_data.py` |
| Original TF-IDF/K-Means, retrieval and historical agent | unchanged `core.py` |
| Benchmark inputs and expected behavior | `benchmark_cases.py`, generated `evaluation/benchmark_cases.json` |
| Benchmark execution/scoring/chart | `benchmark.py` |
| Class-style Inspect tasks and Colab | `inspect_benchmark.py`, `Device_Insight_Inspect_Benchmark.ipynb`, `requirements-inspect.txt` |
| Inspect log-to-results export and Codespace setup | `summarize_inspect.py`, `CODESPACE_COLAB.md`, `scripts/run_provider.sh` |
| ML reproduction | `evaluate_ml.py`, `evaluation/ml_results.json` |
| Original preprocessing | unchanged `prepare_local_subset.py`, repository `prepare_data.py` |
| Portfolio | `provider_app.py` → `overview()` |
| Walkthrough | `WALKTHROUGH.md` |
| Original research app | unchanged `app.py` in this folder |

## Verification and remaining final-deliverable tasks

Run:

```powershell
cd device-insight
python -m unittest -v test_core.py test_api_config.py test_ui.py test_provider.py
python evaluate_ml.py
python benchmark.py --check
```

Unit/UI checks cover source retrieval, fitting, cited-ID guards, credential sanitization, model-call contracts using scripted responses, unsupported fact rejection, conflict routing, Unknown/No/skip distinctions, no historical payload in drafts, device-change invalidation, manual end-to-end journey, edits/back navigation, optional historical reruns, setup navigation and the original research screens. Scripted API tests are not live model evidence. Browser inspection confirmed the mobile-width native layout and manual account → follow-ups → editable-draft screen with JSON download control; the browser run did not exercise a live API call.

Actual verification on November 29, 2026: **31 tests passed** (original core/configuration/research UI plus new pipeline/provider UI). The revised single-answer follow-ups, scripted AI success and failure paths, and excluded lot-number payload were included. One inspected deterministic success accepted the quote “Screen froze” and preserved it into the draft. One inspected guard failure rejected a proposed patient injury absent from that account. These demonstrate code behavior with scripted responses, not live-model effectiveness. ML reproduction and the 24-case fixture check also completed; live `--run` stopped with the exact missing-key message before making requests.

Before demo/final submission:

1. Configure a valid API key and demonstrate live extraction, follow-up confirmation, arrangement and optional historical explanation with fictional data.
2. Run the live benchmark, inspect example pairs using the rubric, publish actual metrics/chart/raw reviewed evidence, and write two findings-based improvements. This is the main evaluation blocker.
3. Record the walkthrough and add its real video URL/embed to the overview. Do not label the script as a video.
4. Review the local changes; commit/push to the intended repository branch when ready. Nothing was pushed or deployed by this implementation.
5. Publish the Streamlit app using repository `kshaw101/MAUDE-2.0`, branch `checkpoint2-hosting`, entry point `device-insight/provider_app.py`. Add secrets in the host's secret settings, not Git. Check the hosted app and JSON download. Use the published `?view=overview` URL as the portfolio and its main workflow as the prominent app action. Hosting account, access policy and public URL remain to be configured.
6. Optionally refresh the historical subset using the provenance/date/model guidance above; this is not necessary for the provider draft demo. Clearly label the existing subset if used.
