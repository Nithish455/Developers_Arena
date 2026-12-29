"""Create an offline interactive HTML dashboard without extra libraries."""
import json
from pathlib import Path


def create_dashboard(df, path):
    columns = ['Date', 'Month', 'Branch', 'Customer_Type', 'Product_Line', 'Total', 'Quantity', 'Payment']
    data = df[columns].copy()
    data['Date'] = data['Date'].dt.strftime('%Y-%m-%d')
    # Only the columns needed by the dashboard are included.
    records = json.dumps(data.to_dict('records'), ensure_ascii=False).replace('<', '\\u003c')
    template = Path(__file__).with_name('dashboard_template.html').read_text(encoding='utf-8')
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(template.replace('__DATA__', records), encoding='utf-8')
    return path
