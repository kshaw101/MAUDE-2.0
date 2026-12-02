"""Public report data only; never cache provider-entered text."""
import io
import os
import re
from pathlib import Path
import pandas as pd
from threadpoolctl import threadpool_limits
from core import validate_reports, fit_model

ROOT = Path(__file__).parent


def data_path():
    return Path(os.getenv('MAUDE_DATA_DIR', str(ROOT))) / 'local-reports.csv'


def load_reports():
    path = data_path()
    if path.stat().st_size > 15 * 1024 * 1024:
        raise ValueError('Prepared subset must be under 15 MB.')
    df = validate_reports(pd.read_csv(path, dtype=str, keep_default_na=False))
    df['source'] = 'Local MAUDE subset (provenance unverified)'
    return df


def train_public(csv_bytes, k=5):
    # Avoid excessive native-thread overhead on high-core development machines.
    with threadpool_limits(limits=2):
        return fit_model(pd.read_csv(io.BytesIO(csv_bytes), dtype=str, keep_default_na=False), k)


def find_devices(df, company, query):
    pairs = df[['manufacturer', 'device']].drop_duplicates()
    if company.strip():
        pairs = pairs[pairs.manufacturer.str.contains(company.strip(), case=False, regex=False)]
    if query.strip():
        pairs = pairs[pairs.device.str.contains(query.strip(), case=False, regex=False)]
    return pairs.sort_values(['manufacturer', 'device']).head(40).to_dict('records')


def identification_basis(label):
    # The prepared subset discarded model/UDI columns. Do not upgrade brand-like labels to exact model matches.
    return 'Device-family / source label only; exact model not established by this extract'


def match_basis(row, device):
    if device['manufacturer'].casefold() not in ('unknown', '') and row['manufacturer'].casefold() == device['manufacturer'].casefold() and row['device'].casefold() == device['device'].casefold():
        return 'Same source company + device label; exact model unverified'
    return 'Broader text match; product association not established'
