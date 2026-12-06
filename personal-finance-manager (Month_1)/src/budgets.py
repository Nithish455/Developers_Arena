"""Reads and saves monthly spending limits."""

import csv
from decimal import Decimal
from pathlib import Path


def load_budgets(path):
    path = Path(path)
    if not path.exists():
        return {}
    with path.open(newline='', encoding='utf-8') as handle:
        reader = csv.DictReader(handle)
        if not {'month', 'amount'}.issubset(reader.fieldnames or []):
            raise ValueError('Budget CSV has missing columns')
        budgets = {}
        for row in reader:
            budgets[row['month']] = Decimal(row['amount'])
        return budgets


def save_budgets(budgets, path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix('.tmp')
    with temp.open('w', newline='', encoding='utf-8') as handle:
        writer = csv.writer(handle)
        writer.writerow(['month', 'amount'])
        for month, amount in sorted(budgets.items()):
            writer.writerow([month, str(amount)])
    temp.replace(path)
