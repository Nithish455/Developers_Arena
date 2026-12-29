"""Retail-specific cleaning, validation and analysis."""
import numpy as np
import pandas as pd
from scipy import stats

REQUIRED = ['Invoice_ID', 'Branch', 'City', 'Customer_Type', 'Gender',
            'Product_Line', 'Unit_Price', 'Quantity', 'Tax', 'Total',
            'Date', 'Time', 'Payment', 'Rating']
NUMERIC = ['Unit_Price', 'Quantity', 'Tax', 'Total', 'Rating']
TEXT = ['Invoice_ID', 'Branch', 'City', 'Customer_Type', 'Gender',
        'Product_Line', 'Payment']
DAY_ORDER = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']


def prepare_sales(raw):
    missing = sorted(set(REQUIRED) - set(raw.columns))
    if missing:
        raise ValueError(f'Missing columns: {missing}')
    df = raw[REQUIRED].copy()
    for column in TEXT:
        df[column] = df[column].astype('string').str.strip().replace('', pd.NA)
    for column in NUMERIC:
        df[column] = pd.to_numeric(df[column], errors='coerce')
    df['Date'] = pd.to_datetime(df['Date'], format='%Y-%m-%d', errors='coerce')
    times = pd.to_datetime(df['Time'], format='%H:%M', errors='coerce')
    df['Hour'] = times.dt.hour

    # Check hard rules separately from the unverified accounting assumption.
    duplicate = df.duplicated()
    duplicate_id = df['Invoice_ID'].duplicated(keep=False)
    # Keep the first exact copy; quarantine conflicting invoice IDs.
    conflicting_id = df.loc[~duplicate, 'Invoice_ID'].duplicated(keep=False)
    conflicting_id = df['Invoice_ID'].isin(df.loc[conflicting_id[conflicting_id].index, 'Invoice_ID'])
    missing_value = df[REQUIRED + ['Hour']].isna().any(axis=1)
    finite = np.isfinite(df[NUMERIC]).all(axis=1)
    invalid_range = (~finite | (df['Unit_Price'] <= 0) | (df['Quantity'] <= 0)
                     | (df['Quantity'] % 1 != 0) | (df['Tax'] < 0)
                     | (df['Total'] <= 0) | ~df['Rating'].between(0, 10))
    invalid = duplicate | conflicting_id | missing_value | invalid_range
    clean = df.loc[~invalid].copy()
    rejected = raw.loc[invalid].copy()
    rejected['Reason'] = ''
    for flag, reason in [(duplicate, 'Exact duplicate'), (conflicting_id, 'Conflicting invoice ID'),
                         (missing_value, 'Missing or unparseable value'), (invalid_range, 'Invalid numeric range')]:
        mask = flag.loc[rejected.index]
        rejected.loc[mask, 'Reason'] += reason + '; '
    clean['Quantity'] = clean['Quantity'].astype(int)
    clean['Hour'] = clean['Hour'].astype(int)
    clean['Month'] = clean['Date'].dt.to_period('M').astype(str)
    clean['Weekday'] = clean['Date'].dt.day_name()
    clean['Calculated_Total'] = (clean['Unit_Price'] * clean['Quantity'] + clean['Tax']).round(2)
    clean['Total_Difference'] = (clean['Total'] - clean['Calculated_Total']).round(2)
    clean['Reconciliation_Flag'] = clean['Total_Difference'].abs() > 0.01
    for column in ['Branch', 'City', 'Customer_Type', 'Gender', 'Product_Line', 'Payment', 'Month', 'Weekday']:
        clean[column] = clean[column].astype('category')
    audit = pd.Series({
        'Raw rows': len(raw), 'Exact duplicate rows': int(duplicate.sum()),
        'Rows with repeated invoice IDs': int(duplicate_id.sum()),
        'Conflicting invoice ID rows': int(conflicting_id.sum()),
        'Missing / unparseable rows': int(missing_value.sum()),
        'Invalid numeric range rows': int(invalid_range.sum()),
        'Rows excluded': len(rejected), 'Valid rows retained': len(clean),
        'Conditional reconciliation flags': int(clean['Reconciliation_Flag'].sum())
    }, name='Count')
    return clean, audit, rejected


def grouped_sales(df, column):
    """One aggregation for counts, recorded value, quantity and average."""
    return df.groupby(column, observed=True).agg(
        Transactions=('Invoice_ID', 'size'),
        Recorded_Total=('Total', 'sum'),
        Units=('Quantity', 'sum'),
        Average_Transaction=('Total', 'mean')
    )


def analyze_sales(df):
    if df.empty:
        raise ValueError('No usable rows remain after validation.')
    results = {}
    for label, col in [('daily', 'Date'), ('monthly', 'Month'), ('products', 'Product_Line'),
                       ('branches', 'Branch'), ('cities', 'City'), ('customer_types', 'Customer_Type'),
                       ('payments', 'Payment'), ('hourly', 'Hour')]:
        results[label] = grouped_sales(df, col)
    # No transaction on a calendar day may mean closure or missing data.
    daily = results['daily'].sort_index()
    weekday = daily.groupby(daily.index.day_name())['Recorded_Total'].agg(['mean', 'size'])
    results['weekday'] = weekday.reindex(DAY_ORDER).rename(columns={'mean': 'Mean_Observed_Day_Total', 'size': 'Observed_Days'})
    return results


def membership_test(df):
    """Welch's t-test: unequal variance and unequal group sizes allowed."""
    member = df.loc[df['Customer_Type'] == 'Member', 'Total']
    normal = df.loc[df['Customer_Type'] == 'Normal', 'Total']
    test = stats.ttest_ind(member, normal, equal_var=False)
    diff = member.mean() - normal.mean()
    variance_m = member.var(ddof=1) / len(member)
    variance_n = normal.var(ddof=1) / len(normal)
    se = np.sqrt(variance_m + variance_n)
    dof = (variance_m + variance_n)**2 / (variance_m**2 / (len(member)-1) + variance_n**2 / (len(normal)-1))
    margin = stats.t.ppf(.975, dof) * se
    return {'member_n': len(member), 'normal_n': len(normal),
            'member_mean': member.mean(), 'normal_mean': normal.mean(),
            'difference': diff, 'ci_low': diff-margin, 'ci_high': diff+margin,
            't': test.statistic, 'p': test.pvalue}
