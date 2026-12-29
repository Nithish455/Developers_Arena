"""Shared cleaning, statistical summaries, plotting and export helpers."""
from pathlib import Path
from html import escape
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from IPython.display import display, Image
from .analysis_utils import data_quality, save_chart

COLOR = '#087F8C'
PALETTE = ['#087F8C', '#536D86', '#E0A34B', '#8064A2', '#CB6B51']


def load_data(path, required, **options):
    data = pd.read_csv(path, **options)
    missing = set(required) - set(data.columns)
    if missing:
        raise ValueError(f'Missing required columns: {sorted(missing)}')
    print(f'{len(data):,} rows × {len(data.columns)} columns')
    display(data.head())
    display(data_quality(data))
    return data


def validate_rows(raw, keys, numeric, text, date=None, optional_numeric=(), optional_text=(), rules=None):
    """Reject genuinely invalid rows; preserve permitted missing values and corrections.

    Keys are checked after conversion. Exact repeats keep the first occurrence;
    conflicting keys are quarantined, not arbitrarily resolved.
    """
    df = raw.copy()
    for col in text:
        df[col] = df[col].astype('string').str.strip().replace('', pd.NA)
    for col in numeric:
        df[col] = pd.to_numeric(df[col], errors='coerce')
    if date:
        df[date] = pd.to_datetime(df[date], errors='coerce')
    required = [c for c in keys + list(numeric) + list(text) + ([date] if date else [])
                if c not in optional_numeric and c not in optional_text]
    required = list(dict.fromkeys(required))
    duplicates = df.duplicated()
    unique = df.loc[~duplicates]
    conflicting_keys = unique.loc[unique.duplicated(keys, keep=False), keys]
    conflicts = pd.MultiIndex.from_frame(df[keys]).isin(pd.MultiIndex.from_frame(conflicting_keys))
    conflicts = pd.Series(conflicts, index=df.index)
    missing = df[required].isna().any(axis=1)
    nonfinite = pd.Series(False, index=df.index)
    for col in numeric:
        # Optional missing observations are meaningful; non-finite values are not.
        nonfinite |= df[col].notna() & ~np.isfinite(df[col])
        nonfinite |= raw[col].notna() & df[col].isna()
    invalid_range = rules(df).fillna(False) if rules else pd.Series(False, index=df.index)
    reasons = pd.Series('', index=df.index)
    for condition, label in [(duplicates, 'exact duplicate'), (conflicts, 'conflicting key'),
                             (missing, 'missing or invalid required value'), (nonfinite, 'non-numeric/non-finite value'),
                             (invalid_range, 'invalid range')]:
        reasons.loc[condition] += label + '; '
    valid = reasons.eq('')
    clean = df.loc[valid].copy()
    rejected = raw.loc[~valid].copy()
    rejected['Reason'] = reasons.loc[~valid]
    audit = pd.Series({'Raw rows': len(raw), 'Exact duplicates': int(duplicates.sum()),
                       'Conflicting key rows': int(conflicts.sum()), 'Missing required rows': int(missing.sum()),
                       'Invalid numeric rows': int(nonfinite.sum()), 'Invalid range rows': int(invalid_range.sum()),
                       'Rejected rows': len(rejected), 'Retained rows': len(clean)}, name='Count')
    assert len(raw) == len(clean) + len(rejected)
    assert not clean.duplicated(keys).any()
    return clean, rejected, audit


def summary_stats(df, columns):
    """Count, mean, median, spread and range in one reusable table."""
    return df[columns].agg(['count', 'mean', 'median', 'std', 'min', 'max']).T


def export_quality(root, slug, clean, rejected, audit):
    display(audit.to_frame())
    clean.to_csv(root / 'data' / f'{slug}_cleaned.csv', index=False)
    rejected.to_csv(root / 'data' / f'{slug}_rejected.csv', index=False)
    audit.to_csv(root / 'reports' / f'{slug}_quality.csv', header=True)


class Charts:
    """One routine to save and display every chart; keeps notebooks readable."""
    def __init__(self, folder):
        self.folder = Path(folder)
        self.paths = {}
        sns.set_theme(style='whitegrid', palette=PALETTE)

    def add(self, name, fig):
        fig.tight_layout()
        path = save_chart(fig, self.folder, name + '.png')
        self.paths[name] = path
        plt.close(fig)
        display(Image(filename=str(path)))
        return path

    def hist(self, name, series, title, xlabel, bins=25):
        fig, ax = plt.subplots(figsize=(8, 3.6))
        ax.hist(series.dropna(), bins=bins, color=COLOR, edgecolor='white')
        ax.set(title=title, xlabel=xlabel, ylabel='Observations')
        return self.add(name, fig)

    def bars(self, name, series, title, xlabel, horizontal=True):
        fig, ax = plt.subplots(figsize=(8.5, 4.2))
        if horizontal:
            ordered = series.sort_values()
            ax.barh(ordered.index.astype(str), ordered, color=COLOR)
            ax.set(xlabel=xlabel, ylabel='')
        else:
            ax.bar(series.index.astype(str), series, color=COLOR)
            ax.set(ylabel=xlabel)
            ax.tick_params(axis='x', rotation=30)
        ax.set_title(title)
        return self.add(name, fig)

    def line(self, name, series, title, ylabel, xlabel='Date'):
        fig, ax = plt.subplots(figsize=(9, 3.7))
        ax.plot(series.index, series, color=COLOR, linewidth=1.7)
        ax.set(title=title, ylabel=ylabel, xlabel=xlabel)
        return self.add(name, fig)

    def box(self, name, df, group, value, title, xlabel):
        fig, ax = plt.subplots(figsize=(8.5, 3.8))
        sns.boxplot(data=df, x=value, y=group, color='#8BC5C5', ax=ax)
        ax.set(title=title, xlabel=xlabel, ylabel='')
        return self.add(name, fig)

    def corr(self, name, df, columns, labels=None):
        corr = df[columns].corr()
        drawing = corr.rename(index=labels, columns=labels) if labels else corr
        fig, ax = plt.subplots(figsize=(7.5, 5.6))
        sns.heatmap(drawing, annot=True, fmt='.2f', vmin=-1, vmax=1,
                    center=0, cmap='vlag', square=True, ax=ax)
        ax.set_title('Pearson correlation matrix')
        self.add(name, fig)
        return corr


def write_tables(root, slug, tables):
    for name, table in tables.items():
        table.to_csv(root / 'reports' / f'{slug}_{name}.csv')


def write_recommendations(root, slug, findings, recommendations, limitations):
    content = '# Findings and recommendations\n\n## Findings\n' + '\n'.join(f'- {v}' for v in findings)
    content += '\n\n## Recommendations\n' + '\n'.join(f'- {v}' for v in recommendations)
    content += '\n\n## Limitations\n' + '\n'.join(f'- {v}' for v in limitations)
    (root / 'docs' / f'{slug}_recommendations.md').write_text(content, encoding='utf-8')


def interactive_summary(path, title, description, tables):
    """Offline dashboard: choose a summary table and numeric measure.

    The shared tables power both analysis and dashboard; no record-level
    replication or external JavaScript libraries are needed.
    """
    options = {}
    for name, table in tables.items():
        frame = table.select_dtypes(include='number').copy()
        frame.index = frame.index.map(str)
        options[name] = {'labels': list(frame.index), 'metrics': {
            col: [None if pd.isna(v) else round(float(v), 6) for v in frame[col]]
            for col in frame.columns}}
    data = json.dumps(options, allow_nan=False).replace('<', '\\u003c')
    template = Path(__file__).with_name('summary_dashboard.html').read_text(encoding='utf-8')
    path = Path(path)
    path.write_text(template.replace('__TITLE__', escape(title)).replace('__DESCRIPTION__', escape(description))
                    .replace('__DATA__', data), encoding='utf-8')
    return path
