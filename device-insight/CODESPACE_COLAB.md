# Bring the provider workflow into Codespaces and run Inspect in Colab

The provider app remains Streamlit. The original research app and root dashboard remain intact. Inspect is installed only in its own benchmark environment. No cloud resources or accounts are created by these files.

## Demo website (published December 1)

[Open Device Insight](https://kshaw-device-insight-demo.streamlit.app/). This is the instructor-facing Streamlit Community Cloud link. The hosting service runs the app without an open Codespace or local terminal. Its sharing setting was verified as public. The original research and dashboard apps remain separate.

Deployment: repository `kshaw101/MAUDE-2.0`, branch `checkpoint2-hosting`, entrypoint `device-insight/provider_app.py`, Python 3.12, dependencies from `device-insight/requirements.txt`. `vercel.json` disables Vercel auto-deployment for this branch only.

The new host does not inherit GitHub Codespaces secrets. Open the new app's **Manage app → Settings → Secrets** and privately enter a top-level TOML setting:

```toml
OPENAI_API_KEY = "your-own-key-goes-here"
```

Never commit the real value or paste it into chat. Top-level Streamlit secrets are exposed as environment variables, which the existing app reads. AI requests use the key owner's API credit. After saving, wait for the app to restart, then verify a fictional event with **Check details → Prepare draft**. Hosted manual drafting, file download, and company search have been tested; live AI on this new host is pending that secret and an actual request. The key already tested in the Codespace continues to work there.

## 1. Update your existing Codespace safely

Open the **same existing Codespace** from GitHub. In its terminal, first inspect your work:

```bash
git status --short --branch
git branch --show-current
```

The intended branch is `checkpoint2-hosting`. If there are existing uncommitted edits, preserve them with a commit or download a backup before pulling. Do not reset, discard or overwrite them. If a different branch is checked out, preserve its edits first; then switch with `git switch checkpoint2-hosting`. Do not create a second Codespace just to get these changes.

Once the working tree is clean and the branch is correct:

```bash
git pull --ff-only origin checkpoint2-hosting
```

`--ff-only` stops rather than rewriting a diverged history. If it reports divergence, stop and reconcile the actual changes; never force-pull. Confirm the new files exist:

```bash
ls device-insight/provider_app.py device-insight/Device_Insight_Inspect_Benchmark.ipynb
bash scripts/run_provider.sh
```

The launch script creates an app environment at `~/.venvs/device-insight-provider`, outside the repository. It leaves any original `.venv` alone. In the Codespaces **Ports** panel, open port **8501** in the browser. Keep its visibility private while testing. If the original app already occupies that port, run `PORT=8502 bash scripts/run_provider.sh` and open port 8502 instead. Installing or restarting the app does not preserve a previous in-memory draft: download drafts first.

Use company/device names and the optional lot field, enter a fictional account, run **Check details** or continue without AI, correct missing details, and download your draft. JSON is under **Need a structured copy?** Use **About this project** for the portfolio view. Configure `OPENAI_API_KEY` as a Codespaces secret or in a gitignored `device-insight/.env`; use no patient-identifying data. Never paste the key into source or chat.

### If GitHub publishing was blocked

Use the separately supplied **provider-update ZIP**, which contains only the new/changed files, plus a manifest with hashes. It contains no `.git`, virtual environment, API keys, or raw MAUDE ZIPs. Upload it into your existing Codespace. First extract into a temporary folder and review file names; do not overwrite your working checkout blindly.

If the supplied patch is available, from a clean checkout at the stated base commit:

```bash
git apply --check device-insight-provider.patch
git apply device-insight-provider.patch
```

`--check` must pass before applying. If it fails, your Codespace differs: preserve the local edits and compare the patch before merging. The full update includes both the provider app and Inspect files. Uploading a ZIP to Colab alone does not update Codespaces or GitHub.

## 2. Open the Inspect notebook in Colab

After publishing the branch, open:

[Open Device Insight Inspect benchmark in Colab](https://colab.research.google.com/github/kshaw101/MAUDE-2.0/blob/checkpoint2-hosting/device-insight/Device_Insight_Inspect_Benchmark.ipynb)

Alternatively, download `Device_Insight_Inspect_Benchmark.ipynb` from the delivered update and use **Colab → File → Upload notebook**. Save your own copy if you want to retain results and notes. This is a new project-specific notebook; the class notebook is not modified.

Follow the notebook sections in order:

1. Clone the updated source branch.
2. Install `requirements-inspect.txt` in the Colab runtime.
3. Add `OPENAI_API_KEY` using Colab **Secrets** (key icon), enable access, and run the configuration cell. Never write a literal key into a cell. Use a valid key with billing/model access; replace any key exposed in the original shared notebook.
4. Review the 24 frozen cases and scoring rubric before running.
5. Run the 3-case smoke test for both arms (ordinary 01, contradiction 13, injection 19).
6. Set `RUN_FULL_BENCHMARK = True` and run all **24 cases per arm**. A smoke test is not the final benchmark.
7. Inspect the real comparison table/chart and at least six matched sample pairs.
8. Write one actual success and one actual failure/limitation, and two evidence-based improvements in the manual review file.
9. Download the results ZIP before disconnecting Colab.

The full run makes at most 96 model requests (including one possible extraction repair per pipeline case), plus the separate smoke run. It can incur API charges. There is no paid LLM judge by default. A safe rejection of an attack is a successful defense; do not manufacture a red-team failure.

### Colab source fallback when the branch is not yet published

The update ZIP overlays a base repository. In Colab, cell 1 may correctly stop if `inspect_benchmark.py` is missing. Before its assertion, clone the original repository if necessary, then upload/extract the update ZIP into `/content/MAUDE-2.0` using Colab's Files panel. Check the paths match the manifest. Rerun cell 1 after the update exists. Do not upload your local `.venv` or `.env`. The notebook and benchmark require only fictional fixtures, not the MAUDE corpus.

## 3. What changed from the class notebook

Same Inspect pattern: `MemoryDataset` / `Sample` → `Task` / custom solver → scorer → `eval` → `.eval` logs and summaries. The class compared closed-book versus web access; this compares one prompt versus the validated event-documentation pipeline. Both arms use the same 24 cases and model (`openai/gpt-4.1-mini` by default).

The SDK calls reuse the app's structured-output prompts, schemas, validators and routing. They run inside an async Inspect solver. Inspect's built-in generation token counter does not capture the external SDK calls; actual requests, outputs, per-call latency and available usage are recorded in each sample's metadata. Do not report zero token use from the Inspect header as actual usage. No API key is included in request metadata.

The custom scorer reuses `benchmark.score`: field accuracy, structure and exact-quote grounding, missing-question F1, conflict detection, unsupported-field count, draft fidelity and task success. Every Inspect aggregate has a mean and standard error. Semantic field placement/medical meaning still require the manual rubric. This evaluates the pre-confirmation agent stages and extractive drafting, not a human interaction study or historical retrieval quality.

## 4. Run Inspect directly in Codespaces (optional)

Keep the app and benchmark environments separate:

```bash
python3 -m venv ~/.venvs/device-insight-inspect
~/.venvs/device-insight-inspect/bin/python -m pip install -r device-insight/requirements-inspect.txt
cd device-insight
~/.venvs/device-insight-inspect/bin/inspect eval inspect_benchmark.py@device_baseline inspect_benchmark.py@device_pipeline \
  --model openai/gpt-4.1-mini --max-samples 1 --max-tasks 1 --log-dir evaluation/inspect-live/logs
```

The command needs `OPENAI_API_KEY` in the terminal environment. Use the actual baseline and pipeline log paths produced by the run:

```bash
~/.venvs/device-insight-inspect/bin/python summarize_inspect.py PATH_TO_BASELINE.eval PATH_TO_PIPELINE.eval \
  --output evaluation/inspect-live
```

The exporter refuses mismatched IDs, duplicate rows, different models, or incomplete Inspect logs. It labels fewer than 24 cases as smoke-test-only. Keep all errors in the analysis; do not drop failing cases to improve scores.

## 5. Tests and evidence

App tests use the app environment. Inspect tests use the separate benchmark environment:

```bash
~/.venvs/device-insight-provider/bin/python -m unittest discover -s device-insight -p 'test_provider.py' -v
cd device-insight
~/.venvs/device-insight-inspect/bin/python -m unittest -v test_inspect_benchmark.py
```

The Inspect tests use scripted responses to verify real Inspect task/solver/scorer/log/export plumbing without paid model calls. They are not live benchmark results. No live benchmark success rate is claimed until a real run exists. Notebook cells are delivered with cleared execution counts and outputs.
