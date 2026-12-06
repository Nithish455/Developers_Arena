"""Calculates spending summaries and creates reports."""

import csv
from decimal import Decimal
from pathlib import Path


def summary(expenses):
    # Add up expenses in each category using a regular dictionary.
    category_totals = {}
    total = Decimal('0.00')
    for expense in expenses:
        category = expense.category
        if category not in category_totals:
            category_totals[category] = Decimal('0.00')
        category_totals[category] += expense.amount
        total += expense.amount

    count = len(expenses)
    average = total / count if count else Decimal('0.00')
    return {
        'total': total,
        'count': count,
        'average': average,
        'categories': dict(sorted(category_totals.items())),
    }


def monthly(expenses, year, month):
    matching_expenses = []
    for expense in expenses:
        if expense.date.year == year and expense.date.month == month:
            matching_expenses.append(expense)
    return matching_expenses


def export_monthly(expenses, year, month, folder):
    selected = monthly(expenses, year, month)
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f'report_{year}_{month:02d}.csv'
    with path.open('w', newline='', encoding='utf-8') as handle:
        writer = csv.writer(handle)
        writer.writerow(['Date', 'Category', 'Amount', 'Description'])
        for expense in selected:
            writer.writerow([expense.date.isoformat(), expense.category, str(expense.amount), expense.description])
        writer.writerow(['TOTAL', '', str(summary(selected)['total']), ''])
    return path


def create_chart(expenses, path):
    try:
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
    except ImportError as exc:
        raise RuntimeError('Install matplotlib: pip install -r requirements.txt') from exc
    categories = summary(expenses)['categories']
    if not categories:
        raise ValueError('No expenses available for a chart')
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.bar(list(categories), [float(v) for v in categories.values()])
    ax.set_title('Spending by category')
    ax.set_ylabel('Amount (INR)')
    ax.tick_params(axis='x', rotation=30)
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    plt.close(fig)
    return path
