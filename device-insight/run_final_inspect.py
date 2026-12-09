"""Explicit live evaluation entry point; run with the isolated Inspect environment."""
import argparse
import json
import os
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI
from inspect_ai import eval
from inspect_benchmark import device_baseline, device_pipeline
from summarize_inspect import export_logs
from api_config import resolve_api_key, key_problem, public_api_error


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--run',action='store_true',help='Make paid live model calls for both 24-case arms')
    args=parser.parse_args()
    if not args.run:
        parser.error('Use --run explicitly for the live benchmark.')
    root=Path(__file__).parent
    load_dotenv(root/'.env')
    key=resolve_api_key('',os.getenv('OPENAI_API_KEY'))
    problem=key_problem(key)
    if not key or problem:
        raise SystemExit(problem or 'Configure OPENAI_API_KEY privately before running the benchmark.')
    # Stop on configuration/authentication errors before attempting all 48 case-runs.
    # Never print the raw SDK exception, which can contain credential fragments.
    try:
        OpenAI(api_key=key,timeout=25,max_retries=0).responses.create(
            model='gpt-4.1-mini',input='Reply with OK only.',max_output_tokens=16,store=False)
    except Exception as exc:
        print('BENCHMARK NOT STARTED: '+public_api_error(exc),flush=True)
        raise SystemExit(1) from None
    os.environ['OPENAI_API_KEY']=key
    print('API access verified. Running 24 cases per arm in Inspect (48 case-runs).',flush=True)
    destination=root/'evaluation'/'inspect-final'
    logs=eval([device_baseline(),device_pipeline()],model='openai/gpt-4.1-mini',
              max_samples=2,max_tasks=1,log_dir=str(destination/'logs'),display='plain')
    if any(log.status!='success' for log in logs):
        raise RuntimeError('Inspect did not complete both tasks. Keep logs; do not claim complete results.')
    summary,rows=export_logs([log.location for log in logs],destination)
    public={'summary':summary,'rows':rows}
    (root/'evaluation'/'final_benchmark.json').write_text(json.dumps(public,indent=2),encoding='utf-8')
    print(json.dumps({'cases_per_arm':summary['cases_per_arm'],'baseline':summary['baseline'],
                      'pipeline':summary['pipeline'],'saved':'evaluation/final_benchmark.json'},indent=2))


if __name__=='__main__':
    main()
