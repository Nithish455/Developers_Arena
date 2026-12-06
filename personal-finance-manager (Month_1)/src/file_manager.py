"""Reads, saves and backs up expense records."""

import csv
import shutil
from pathlib import Path
from datetime import datetime
from .expense import Expense

FIELDS = ['id', 'date', 'category', 'amount', 'description']


def load_expenses(path):
    path = Path(path)
    if not path.exists():
        return []
    with open(path, 'r', newline='', encoding='utf-8') as file:
        reader = csv.reader(file)
        header = next(reader, [])
        if not set(FIELDS).issubset(header):
            raise ValueError('Expense CSV has missing columns')
        expenses = []
        for row in reader:
            if not row:
                continue
            if len(row) != len(header):
                raise ValueError('Expense CSV has an invalid row')
            record = dict(zip(header, row))
            expense = Expense(record['amount'], record['category'],
                              record['date'], record['description'], record['id'])
            expenses.append(expense)
        return expenses


def save_expenses(expenses, path='expenses.csv'):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    # Save to a temporary file before replacing the original.
    temp = path.with_suffix('.tmp')
    with open(temp, 'w', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        writer.writerow(FIELDS)
        for expense in expenses:
            writer.writerow([expense.id, expense.date.isoformat(),
                             expense.category, str(expense.amount),
                             expense.description])
    temp.replace(path)


def backup(path, backup_dir):
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError('No expense data to back up')
    backup_dir = Path(backup_dir)
    backup_dir.mkdir(parents=True, exist_ok=True)
    target = backup_dir / f'expenses_{datetime.now():%Y%m%d_%H%M%S_%f}.csv'
    shutil.copy2(path, target)
    return target


def restore(backup_path, data_path):
    backup_path = Path(backup_path)
    if not backup_path.is_file():
        raise FileNotFoundError('Backup not found')
    expenses = load_expenses(backup_path)  # validate before overwriting
    save_expenses(expenses, data_path)
    return len(expenses)
