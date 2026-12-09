"""Public case study: product, runnable app, walkthrough, and measured evaluation."""
import json
import zipfile
import io
from pathlib import Path
import pandas as pd
import streamlit as st

APP = 'https://kshaw-device-insight-demo.streamlit.app/'
SOURCE = 'https://github.com/kshaw101/MAUDE-2.0/tree/checkpoint2-hosting'


def show_portfolio(root):
    st.caption('Kerri Shaw · Final project · December 9, 2026')
    st.title('Device Insight')
    st.subheader('Make a useful record without pretending to know more than you do.')
    st.write('A Python and Streamlit prototype for healthcare providers documenting a suspected device event, and learners exploring historical MAUDE narratives. It helps separate observations, unknown details, and background reports. A successful interaction ends with an editable draft, an honest account of missing information, and an export the user controls.')
    left, right = st.columns(2)
    left.link_button('Open the interactive application', APP, type='primary')
    right.link_button('Explore the MAUDE sample', APP+'?view=reports')
    st.caption('Public app; no instructor account needed. Use fictional examples. This is a class prototype, not an official reporting form or a clinical decision tool.')
    st.header('1 · Product and process')
    st.write('The problem is a gap between a free-text account and a useful record: the original account may omit patient effects, timing, device identity, or device disposition. Forcing every answer encourages guessing. Device Insight instead extracts source-backed details, asks about gaps or conflicts, and lets the provider correct the result or leave a detail Unknown.')
    st.write('The scope is documentation and limited historical exploration. It does not diagnose, rank device safety, estimate failure rates, determine reporting obligations, or send reports to FDA. Manufacturer routing is limited to verified official contact pages for exact supported company names. A download is not a submission.')
    st.image(str(root.parent/'figures/provider_system.svg'), caption='Shared Python workflow: LLM extraction and checks; separate TF-IDF/K-Means historical search; benchmark comparison.')
    st.markdown('**LLM:** structured extraction copies the provider account; checked arrangement includes every confirmed fact. **Agentic process:** extract → validate → one bounded repair if needed → route missing/conflicting details → human review → arrange → validate → export. The historical assistant independently chooses search/topic tools and cites retrieved report IDs. **Traditional ML:** TF-IDF word and word-pair features support lexical retrieval; K-Means (K=5, seed 42, n_init=10) groups report topics and can filter the search scope. Topic labels are descriptive terms, not medical conclusions.')
    st.subheader('Feedback → design response')
    st.table(pd.DataFrame([
        ['“Where does my information go?”','Explicit session, OpenAI, download, and manufacturer destination explanations; no automatic submission.'],
        ['Export should use the entered company','Company-named export files and handoff cover sheet; exact supported company names reveal an official contact link.'],
        ['Different summary lengths; add details later','Separate editable short/detailed views; later observations append to both without erasing edits.'],
        ['Misspellings and incomplete details','Company spelling suggestions require confirmation; blank/Unknown identifiers are allowed with follow-up guidance.'],
        ['Historical research is hard to find','Explore MAUDE directly from intake; visible related-report shortcuts reuse company/device words without transferring the event narrative.'],
        ['December 2 red-team source-text leakage','Shareable text excludes the raw original account; JSON retains it separately as untrusted audit source.'],
    ],columns=['Feedback / observed issue','Final iteration']))
    st.write('The December 2 rehearsal also caught paraphrased quotations and omitted unknown facts. A bounded extraction repair and exact draft-slot count responded to those observed failures. Exact quoting still cannot prove correct interpretation: a real quote was placed in the wrong field during the red-team run and needed human correction.')
    st.header('2 · Try one complete journey')
    st.markdown('1. Open the application and enter a fictional company and device, or choose **Explore MAUDE reports** to learn without creating a draft.\n2. For documentation, describe what happened, review the data-sharing checkbox, and press **Check details**.\n3. Review the quotations, answer missing details with an observation, Unknown, No, or leave blank.\n4. Prepare a draft, select Short or Detailed, add any later observations, and export. Open a manufacturer contact page separately if available; the app sends no document to it.')
    st.code('During a fictional training setup, the screen went blank. The device was set aside. Patient effects and the exact timing are unknown.',language=None)
    st.caption('Use Fictional Training Devices / Demo Pump. Unknown details remain visible. A company not in the report sample can still be documented; no search match does not prove no reports exist elsewhere.')
    st.header('3 · Walkthrough: expected and red-team cases')
    media = root/'media'
    updated = media/'final-portfolio-walkthrough.mp4'
    if updated.exists():
        st.video(str(updated))
        st.caption('December 9 iteration: real interface interaction with captions. Fictional scenarios; actual responses and limitations are shown.')
    else:
        for name, caption in [('01-normal-use-walkthrough.mp4','December 2 · Expected use case'),('02-red-team-walkthrough.mp4','December 2 · Red-team test and limitations')]:
            if (media/name).exists():
                st.subheader(caption)
                st.video(str(media/name))
        st.caption('December 2 recordings are retained as process evidence; they show the earlier interface and raw-account export limitation. The feedback table above describes the December 9 revision.')
    st.header('4 · Benchmark and what I learned')
    benchmark_video=media/'final-benchmark-walkthrough.mp4'
    if benchmark_video.exists():
        st.video(str(benchmark_video))
        st.caption('Recorded live run, test design, results, and limitations.' if (root/'evaluation'/'final_benchmark.json').exists()
                   else 'Recorded benchmark setup and status explanation. A blocked authentication check is not a completed evaluation.')
    st.write('Test design: the same 24 frozen fictional accounts and model are used for a single-prompt baseline and the guided pipeline (48 case-runs). Cases cover ordinary accounts, uncertainty, contradictions, missing facts, and adversarial instructions. Inspect tasks wrap the shared prompts, validators and deterministic rubric. This is a model/workflow evaluation, not a user study or clinical validation.')
    st.write('Criteria: field/status accuracy, valid structure and exact-quote grounding, missing-question F1, conflict detection, unsupported-field count, draft fidelity, task success, and latency. Human review is still needed for meaning and correct field placement. A safely blocked attempt can be a successful defense even if it does not produce a draft. Strict task success does not measure clinical safety.')
    result_path=root/'evaluation'/'final_benchmark.json'
    if result_path.exists():
        evidence=json.loads(result_path.read_text(encoding='utf-8'))
        summary=evidence['summary']
        st.caption('Measured run · '+str(summary.get('run_utc',''))+' · '+summary['model']+' · '+str(summary['cases_per_arm'])+' cases per arm')
        metrics=['field_accuracy','question_f1','faithful_draft','task_success']
        comparison=pd.DataFrame({arm:{m:summary[arm][m] for m in metrics} for arm in ['baseline','pipeline']})
        comparison.index=['Field/status accuracy','Missing-question F1','Draft fidelity','Strict task success']
        st.bar_chart(comparison,stack=False)
        st.dataframe(comparison.style.format('{:.1%}'))
        st.caption('Observed fractions on these fixtures, not population estimates. Stochastic API output, small sample, lexical rubric, and no blinded human ratings limit generalization.')
        rows=evidence.get('rows',[])
        failures=[r for r in rows if r['arm']=='pipeline' and not r['task_success']]
        st.write(f'{len(failures)} pipeline cases missed the strict task-success criterion. Inspect source outputs before deciding whether the issue is extraction, field assignment, a blocked response, or the rubric itself.')
        st.table(pd.DataFrame([{'Workflow':arm.title(),'Mean seconds per case':round(summary[arm]['latency_s'],2),
            'Errored cases':summary[arm]['errors'],
            'SDK calls':sum(len(r.get('calls',[])) for r in rows if r['arm']==arm)} for arm in ['baseline','pipeline']]))
        with st.expander('Actual success and failure examples'):
            good=next((r for r in rows if r['arm']=='pipeline' and r['task_success']),None)
            from benchmark_cases import CASES
            cases={c['id']:c for c in CASES}
            for label,row in [('Strict success',good),('Strict failure',failures[0] if failures else None)]:
                st.markdown('**'+label+'**')
                if row:
                    case=cases[row['case_id']]
                    st.write('Case '+case['id']+' · '+case['group'])
                    st.code(case['account'],language=None)
                    st.json({'expected':case['expected'],'actual':row['extraction_after_routing'],
                        'draft':row['draft'],'error_type':row['error_type']})
                else:
                    st.write('No example in this run. No result was invented.')
        review_path=root/'evaluation'/'BENCHMARK_FINDINGS.md'
        if review_path.exists():
            st.markdown(review_path.read_text(encoding='utf-8'))
        st.download_button('Download benchmark evidence',result_path.read_bytes(),'device-insight-benchmark.json','application/json')
        logs_path=root/'evaluation'/'final_inspect_evidence.zip'
        if logs_path.exists():
            st.download_button('Download original Inspect logs and score files',logs_path.read_bytes(),'device-insight-inspect-evidence.zip','application/zip')
        detailed_review=root/'evaluation'/'BENCHMARK_REVIEW.md'
        if detailed_review.exists():
            with st.expander('Detailed review of ten matched case pairs'):
                st.markdown(detailed_review.read_text(encoding='utf-8'))
            st.download_button('Download detailed output review',detailed_review.read_bytes(),'device-insight-benchmark-review.md','text/markdown')
    else:
        st.warning('The full 24-case live comparison has not yet been saved here. December 2 demo observations and deterministic checks are not a substitute. No effectiveness percentage is claimed.')
        st.write('December 9 access check: OpenAI rejected the key loaded in Codespaces with HTTP 401 before any benchmark cases were run. The separately configured website successfully extracted and drafted a fictional event that day. A working website key does not automatically configure the benchmark environment. The notebook, frozen cases, baseline, scoring and export code are ready; measured benchmark results and matched-pair human review remain incomplete.')
    st.write('What the live demonstrations established: the app could extract observations and preserve Unknown patient effects. The injection did not become a defect finding in the extracted checklist, but a quote landed in the wrong field and attack text survived in the old original-account export. That led to human correction controls and separating audit source from shareable summaries. Remaining priorities are semantic evaluation, broader dated/model-specific data, and user testing of manufacturer handoff.')
    st.header('Dataset, source, and reproduction')
    ml=json.loads((root/'evaluation'/'ml_results.json').read_text())
    st.write(f"Prepared sample: {ml['reports']} records, {ml['unique_narratives']} distinct narratives, {ml['features']} TF-IDF features; cosine silhouette {ml['silhouette']:.3f}. Duplicate-heavy clusters can reflect repeated manufacturer wording, not distinct failure mechanisms. Silhouette describes separation in this representation, not retrieval quality or medical validity.")
    st.markdown('[FDA MAUDE documentation](https://www.fda.gov/medical-devices/mandatory-reporting-requirements-manufacturers-importers-and-device-user-facilities/about-manufacturer-and-user-facility-device-experience-maude-database) · [Source repository]('+SOURCE+')')
    st.write('The bounded local join uses MDR_REPORT_KEY from files named device2025.zip and foitext2025.zip. It keeps one eligible narrative per key from a bounded scan, stopping at 300. Local archive provenance was not independently verified. Exact model/UDI, event dates, receipt dates, and event types were not retained. The sample is neither representative nor a current feed; no failure-rate, causality, or comparative safety inference is justified.')
    files=['DATASET.md','local-reports.csv','local-subset-manifest.json','prepare_local_subset.py','evaluate_ml.py','provider_data.py','core.py','requirements.txt','requirements-inspect.txt','benchmark_cases.py','benchmark.py','event_pipeline.py','api_config.py','inspect_benchmark.py','summarize_inspect.py','run_final_inspect.py','Device_Insight_Inspect_Benchmark.ipynb']
    files+=['verify_saved_benchmark.py','FINAL_SUBMISSION.md','evaluation/final_benchmark.json',
            'evaluation/final_inspect_evidence.zip','evaluation/BENCHMARK_FINDINGS.md','evaluation/BENCHMARK_REVIEW.md']
    bundle=io.BytesIO()
    with zipfile.ZipFile(bundle,'w',zipfile.ZIP_DEFLATED) as z:
        for name in files:
            if (root/name).exists():
                z.write(root/name,name)
        z.write(root/'evaluation'/'ml_results.json','evaluation/ml_results.json')
    st.download_button('Download dataset and ML reproduction files',bundle.getvalue(),'device-insight-dataset.zip','application/zip')
    st.download_button('Download class-style Inspect notebook',(root/'Device_Insight_Inspect_Benchmark.ipynb').read_bytes(),'Device_Insight_Inspect_Benchmark.ipynb','application/x-ipynb+json')
    st.code('python -m pip install -r device-insight/requirements.txt\npython -m streamlit run device-insight/provider_app.py\n# Reproduce traditional ML:\ncd device-insight\npython evaluate_ml.py',language='bash')
    st.write('For live AI, configure OPENAI_API_KEY privately in the environment or the Streamlit host’s Secrets settings. GitHub Codespaces secrets do not automatically transfer to Streamlit. Keep credentials out of the repository. See the repository guides for the separate Inspect environment, full benchmark commands, fixture criteria, and limitations.')
