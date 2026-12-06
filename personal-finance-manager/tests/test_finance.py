from datetime import date
from decimal import Decimal
import pytest
from src.expense import Expense
from src.file_manager import save_expenses, load_expenses, backup, restore
from src.reports import summary, monthly, export_monthly
from src.budgets import save_budgets, load_budgets


def sample():
    return [Expense('150.50', 'Food', date(2026, 11, 11), 'Lunch'),
            Expense('49.50', 'Travel', date(2026, 11, 10), 'Bus'),
            Expense('25', 'Food', date(2026, 10, 10), 'Snack')]


def test_expense_validation():
    for amount in ['-2', '0', 'NaN', 'Infinity', 'abc']:
        with pytest.raises(ValueError):
            Expense(amount, 'Food', date.today(), 'Test')


def test_csv_roundtrip(tmp_path):
    path = tmp_path / 'data' / 'expenses.csv'
    save_expenses(sample(), path)
    loaded = load_expenses(path)
    assert len(loaded) == 3
    assert loaded[0].amount == Decimal('150.50')
    assert len(loaded[0].id) == 32


def test_summary_and_month():
    items = sample()
    assert summary(items)['total'] == Decimal('225.00')
    assert summary(items)['categories']['Food'] == Decimal('175.50')
    assert len(monthly(items, 2026, 11)) == 2
    assert summary([])['average'] == 0


def test_report_and_backup(tmp_path):
    items = sample()
    data = tmp_path / 'expenses.csv'
    save_expenses(items, data)
    saved = backup(data, tmp_path / 'backups')
    save_expenses([], data)
    assert restore(saved, data) == 3
    assert len(load_expenses(data)) == 3
    assert export_monthly(items, 2026, 11, tmp_path / 'reports').exists()


def test_budgets(tmp_path):
    path = tmp_path / 'budgets.csv'
    save_budgets({'2026-11': Decimal('5000')}, path)
    assert load_budgets(path)['2026-11'] == Decimal('5000')
