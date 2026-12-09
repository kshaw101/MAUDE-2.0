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
    st.subheader('From a device problem to a draft you can review.')
    st.write('Device Insight helps healthcare providers document what happened when a device may have malfunctioned. They can check the captured details, mark information Unknown, and download a draft. People who only want to learn can browse the MAUDE report sample without starting a draft.')
    left, right = st.columns(2)
    left.link_button('Open the interactive application', APP, type='primary')
    right.link_button('Explore the MAUDE sample', APP+'?view=reports')
    st.caption('The app is public and uses fictional examples for the demo. It prepares a draft for review; it is not an official reporting form or a clinical decision tool.')
    st.header('1 · Product and process')
    st.write('A provider may be able to describe a device problem without knowing every detail needed for a report. Device Insight pulls out observations from that description and asks about missing or conflicting details. The provider can correct the result, answer Unknown, or skip a question rather than guess.')
    st.write('The app keeps the provider’s account separate from historical reports. MAUDE reports offer background, not proof of a cause or a way to compare device safety. Downloads stay with the user; the app does not send a report to FDA or a manufacturer. For Stryker and Medtronic, a matching company name also opens a verified official contact page. Other companies still get a downloadable draft, but no contact link.')
    st.image(str(root.parent/'figures/provider_system.svg'), caption='Shared Python workflow: LLM extraction and checks; separate TF-IDF/K-Means historical search; benchmark comparison.')
    st.markdown('**LLM:** the model extracts details using quotes from the description, then arranges confirmed facts into a draft. Keeping the original wording makes the result easier to check, although a correct quote can still end up in the wrong field.\n\n**Agentic workflow:** extract details → check structure and quotes → retry once if a check fails → ask about gaps or conflicts → provider review → prepare and check the draft → export. The separate historical assistant can choose search and topic tools and cite the reports it retrieves.\n\n**Traditional ML:** the existing TF-IDF search matches words and word pairs. K-Means groups the sample into five topics, which users can use to narrow a search. These groups describe similar wording, not device safety or causes. The code retains seed 42 and n_init=10 for reproduction.')
    st.subheader('What changed after feedback')
    st.table(pd.DataFrame([
        ['Clarify where information goes','The page explains what goes to OpenAI and what stays in the session. Downloads do not send anything to a manufacturer.'],
        ['Use the company already entered when exporting','The export includes that company name. Supported names also show an official contact link.'],
        ['Offer short and detailed summaries; allow later additions','Both versions can be edited. New observations are added to both without erasing earlier edits.'],
        ['Help with spelling and missing information','Recognized company names and a few common typos get suggestions. Changes need confirmation. Unknown details can stay blank, with a reminder that the manufacturer may ask for them later.'],
        ['Make historical reports easier to find','Users can explore MAUDE from the first page or follow a related-report shortcut. The search reuses company/device words, not the event description.'],
        ['Attack instructions appeared in the original December 2 export','Text downloads now contain the reviewed fields and edits. The original account is kept separately in the optional JSON copy.'],
    ],columns=['Feedback / observed issue','Final iteration']))
    st.write('The December 2 rehearsal exposed two other problems: the model sometimes paraphrased quotes or left Unknown facts out of the draft. The revised checks allow one retry and require a place for each supplied fact. They still cannot check meaning reliably. In the red-team demo, a genuine quote landed in the wrong field and had to be corrected during review.')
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
    st.write('The benchmark compares one structured prompt with the app’s guided workflow. Both use gpt-4.1-mini and the same 24 fictional accounts: nine ordinary cases, nine difficult cases, and six with insufficient details or attack instructions. That gives 48 case-runs. Inspect runs the tasks and records the outputs, using the app’s prompts, validation rules, and scoring code. The test cases and scoring rules stayed unchanged for this run.')
    st.write('The main measures ask four questions: Were the facts and their Unknown/No labels correct? Did follow-up questions cover the missing details (F1)? Did the draft copy all extracted facts without changing them? Did the case pass every required check? The logs also record quote checks, conflicts, invalid values, and response time. These measures test the workflow on these examples; they do not establish clinical safety.')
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
        st.caption('Results from one run on 24 examples per workflow. Model responses can vary, the text-based scoring has limits, and no independent human ratings were collected.')
        rows=evidence.get('rows',[])
        failures=[r for r in rows if r['arm']=='pipeline' and not r['task_success']]
        st.write(f'{len(failures)} pipeline cases did not pass every check. The examples and review below explain where the model made mistakes, where validation blocked a draft, and where the scoring rule is debatable.')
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
                    st.write('This run did not include an example in this category.')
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
    st.write('The live demo showed why review matters: the app preserved unknown patient effects, but it also put a real quote in the wrong field. The December 9 text export leaves out the original attack instructions. Next steps are better field and uncertainty checks, a report sample with dates and model identifiers, and testing the export process with users.')
    st.header('Dataset, source, and reproduction')
    ml=json.loads((root/'evaluation'/'ml_results.json').read_text())
    st.write(f"The prepared sample has {ml['reports']} reports and {ml['unique_narratives']} distinct narratives. TF-IDF produces {ml['features']} features; the K-Means cosine silhouette score is {ml['silhouette']:.3f}. Repeated manufacturer wording contributes to the groups. The silhouette score measures text-cluster separation, not search accuracy or medical significance.")
    st.markdown('[FDA MAUDE documentation](https://www.fda.gov/medical-devices/mandatory-reporting-requirements-manufacturers-importers-and-device-user-facilities/about-manufacturer-and-user-facility-device-experience-maude-database) · [Source repository]('+SOURCE+')')
    st.write('The preparation code joins files named device2025.zip and foitext2025.zip on MDR_REPORT_KEY, keeping one eligible narrative per key and stopping at 300 reports. The original local archives were not independently verified. The prepared file lacks event dates, receipt dates, event types, and exact model/UDI identifiers. It is a small sample, not a current or representative feed, and cannot establish failure rates or compare device safety.')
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
