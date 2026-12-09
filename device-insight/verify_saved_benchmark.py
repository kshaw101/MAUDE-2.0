"""Rescore original saved Inspect logs without making any API requests.

Run with requirements-inspect.txt installed, from any working directory.
"""
import json
import math
import tempfile
import zipfile
from pathlib import Path
from summarize_inspect import export_logs


def main():
    root=Path(__file__).parent/'evaluation'
    published=json.loads((root/'final_benchmark.json').read_text(encoding='utf-8'))
    with tempfile.TemporaryDirectory(prefix='device-insight-saved-review-') as directory:
        destination=Path(directory)
        with zipfile.ZipFile(root/'final_inspect_evidence.zip') as archive:
            assert archive.testzip() is None
            for name in archive.namelist():
                assert (destination/name).resolve().is_relative_to(destination.resolve())
            archive.extractall(destination)
        logs=list(destination.rglob('*.eval'))
        assert len(logs)==2, 'Expected the two original matched-arm Inspect logs.'
        summary,rows=export_logs(logs,destination/'rescored')
        expected=published['summary']
        assert summary['scope']=='full_24_case_benchmark'
        assert summary['cases_sha256']==expected['cases_sha256']
        assert summary['cases_per_arm']==24 and len(rows)==48
        for arm in ['baseline','pipeline']:
            for metric,value in expected[arm].items():
                assert math.isclose(summary[arm][metric],value,abs_tol=1e-12), (arm,metric)
        row_keys={(r['arm'],r['case_id']) for r in rows}
        assert row_keys=={(r['arm'],r['case_id']) for r in published['rows']}
        original={(r['arm'],r['case_id']):r for r in rows}
        assert all(original[(r['arm'],r['case_id'])]==r for r in published['rows'])
        rejected=[r for r in rows if r['arm']=='pipeline' and r['error_type']]
        assert all(r['draft'] is None for r in rejected)
        result={'verification':'passed','framework':'Inspect AI','cases_per_arm':24,
                'matched_rows':48,'all_scores_recomputed_from_original_logs':True,
                'pipeline_validation_errors_without_drafts':len(rejected),
                'cases_sha256':summary['cases_sha256'],'api_calls_made_by_verifier':0}
        print(json.dumps(result,indent=2))
        return result


if __name__=='__main__':
    main()
