"""Small reusable functions for the five-project portfolio."""
from pathlib import Path
import pandas as pd


def find_project_root(anchor='data'):
    """Allow the notebook to run from either notebooks/ or the project root."""
    current = Path.cwd()
    for folder in [current, *current.parents]:
        if (folder / anchor).is_dir() and (folder / 'src').is_dir():
            return folder
    raise FileNotFoundError('Open Jupyter from the extracted portfolio folder.')


def load_and_explore(filename):
    df = pd.read_csv(filename)
    print(f'Dataset shape: {df.shape[0]:,} rows and {df.shape[1]} columns')
    print(f'Exact duplicate rows: {df.duplicated().sum():,}')
    return df


def data_quality(df):
    return pd.DataFrame({
        'Data type': df.dtypes.astype(str),
        'Missing': df.isna().sum(),
        'Distinct': df.nunique()
    })


def save_chart(fig, folder, filename):
    """Save a consistently sized image for reports and notebook display."""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / filename
    fig.savefig(path, dpi=150, bbox_inches='tight', facecolor='white')
    return path
