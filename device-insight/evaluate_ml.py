"""Reproduce training, cluster examples and descriptive metrics without an API key."""
import hashlib
import json
from pathlib import Path
from provider_data import load_reports, train_public, data_path

ROOT = Path(__file__).parent


def main():
    df = load_reports()
    trained, _, matrix, km, score = train_public(df.to_csv(index=False).encode())
    clusters = []
    for cluster, rows in trained.groupby('cluster'):
        # Nearest-to-centroid examples plus an explicitly recorded random review prompt.
        distances = km.transform(matrix[rows.index])[:, int(cluster)]
        positions = distances.argsort()[:3]
        examples = rows.iloc[positions][['report_id', 'device', 'narrative']].to_dict('records')
        peripheral = rows.iloc[distances.argsort()[-2:]][['report_id', 'device', 'narrative']].to_dict('records')
        clusters.append({'cluster': int(cluster), 'theme': rows.theme.iloc[0], 'count': len(rows), 'unique_narratives': int(rows.narrative.str.lower().nunique()), 'nearest_examples': examples, 'peripheral_examples': peripheral})
    result = {'reports': len(df), 'unique_narratives': int(df.narrative.str.lower().nunique()), 'features': matrix.shape[1], 'silhouette': score, 'clusters': clusters,
        'data_sha256': hashlib.sha256(data_path().read_bytes()).hexdigest(),
        'parameters': {'ngram_range': [1, 2], 'stop_words': 'english', 'max_features': 6000, 'sublinear_tf': True, 'K': km.n_clusters, 'random_state': 42, 'n_init': 10},
        'limitations': 'In-sample cosine silhouette, not clinical accuracy. Centroid-nearest examples are favorable; review peripheral examples too. Duplicate wording and templates can dominate groups.'}
    out = ROOT / 'evaluation'
    out.mkdir(exist_ok=True)
    (out / 'ml_results.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
    trained.to_csv(out / 'cluster_assignments.csv', index=False)
    print(json.dumps({k: v for k, v in result.items() if k != 'clusters'}, indent=2))


if __name__ == '__main__':
    main()
