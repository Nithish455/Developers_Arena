"""Connects the menu options to the application features."""

from pathlib import Path
from .expense import Expense
from .file_manager import load_expenses, save_expenses, backup, restore
from .reports import summary, monthly, export_monthly, create_chart
from .budgets import load_budgets, save_budgets
from .utils import read_amount, read_date, read_month


class FinanceApp:
    def __init__(self, root):
        self.root = Path(root)
        self.data_file = self.root / 'data' / 'expenses.csv'
        self.budget_file = self.root / 'data' / 'budgets.csv'
        self.expenses = load_expenses(self.data_file)
        self.budgets = load_budgets(self.budget_file)

    def persist(self):
        save_expenses(self.expenses, self.data_file)

    def show_expenses(self, expenses=None):
        items = self.expenses if expenses is None else expenses
        if not items:
            print('No expenses found.')
        for expense in sorted(items, key=lambda expense: expense.date, reverse=True):
            print(expense)

    def add(self):
        amount = read_amount()
        category = input('Category: ').strip()
        description = input('Description: ').strip()
        day = read_date()
        self.expenses.append(Expense(amount, category, day, description))
        self.persist()
        print('Expense saved successfully.')

    def search(self):
        term = input('Search category or description: ').strip().casefold()
        matching_expenses = []
        for expense in self.expenses:
            if term in expense.category.casefold() or term in expense.description.casefold():
                matching_expenses.append(expense)
        self.show_expenses(matching_expenses)

    def choose_expense(self):
        self.show_expenses()
        if not self.expenses:
            return None
        prefix = input('Enter expense ID (first 8 characters): ').strip().lower()
        matches = [e for e in self.expenses if e.id.startswith(prefix)] if prefix else []
        if len(matches) != 1:
            print('Expense not found or ID is ambiguous.')
            return None
        return matches[0]

    def edit(self):
        item = self.choose_expense()
        if item is None:
            return
        print('Enter new values. Current values are shown above.')
        amount = read_amount()
        category = input('New category: ').strip()
        description = input('New description: ').strip()
        day = read_date()
        replacement = Expense(amount, category, day, description, item.id)
        self.expenses[self.expenses.index(item)] = replacement
        self.persist()
        print('Expense updated.')

    def delete(self):
        item = self.choose_expense()
        if item and input('Type DELETE to confirm: ') == 'DELETE':
            self.expenses.remove(item)
            self.persist()
            print('Expense deleted.')

    def print_summary(self, expenses):
        info = summary(expenses)
        print(f"Count: {info['count']} | Total: ₹{info['total']:,.2f} | Average: ₹{info['average']:,.2f}")
        for category, amount in info['categories'].items():
            print(f'  {category}: ₹{amount:,.2f}')

    def report(self):
        year, month = read_month()
        selected = monthly(self.expenses, year, month)
        self.print_summary(selected)
        path = export_monthly(self.expenses, year, month, self.root / 'reports')
        print(f'Report saved: {path}')
        key = f'{year:04d}-{month:02d}'
        if key in self.budgets:
            spent = summary(selected)['total']
            budget = self.budgets[key]
            print(f'Budget: ₹{budget:,.2f} | Remaining: ₹{budget-spent:,.2f}')
            if spent > budget:
                print('WARNING: Monthly budget exceeded!')

    def set_budget(self):
        year, month = read_month()
        amount = read_amount('Monthly budget (₹): ')
        self.budgets[f'{year:04d}-{month:02d}'] = amount
        save_budgets(self.budgets, self.budget_file)
        print('Budget saved.')

    def chart(self):
        year, month = read_month()
        path = self.root / 'reports' / f'chart_{year}_{month:02d}.png'
        print(f'Chart saved: {create_chart(monthly(self.expenses, year, month), path)}')

    def restore_data(self):
        path = input('Path to backup CSV: ').strip()
        print('Restoring will replace ALL current expenses.')
        if input('Type RESTORE to confirm: ') == 'RESTORE':
            # Protect the current data before overwriting it.
            if self.data_file.exists():
                backup(self.data_file, self.root / 'backups')
            count = restore(path, self.data_file)
            self.expenses = load_expenses(self.data_file)
            print(f'Restored {count} expenses. Budgets are unchanged.')

    def show_summary(self):
        self.print_summary(self.expenses)

    def backup_data(self):
        path = backup(self.data_file, self.root / 'backups')
        print(f'Backup created: {path}')

    def run(self):
        # Each menu number is connected to a method of this class.
        actions = {
            '1': self.add,
            '2': self.show_expenses,
            '3': self.show_summary,
            '4': self.report,
            '5': self.search,
            '6': self.set_budget,
            '7': self.chart,
            '8': self.backup_data,
            '9': self.restore_data,
            '10': self.edit,
            '11': self.delete,
        }
        while True:
            print("""
========================================
        PERSONAL FINANCE MANAGER
========================================
1.  Add expense
2.  View expenses
3.  Category summary
4.  Monthly report
5.  Search expenses
6.  Set monthly budget
7.  Create chart
8.  Backup expenses
9.  Restore expenses
10. Edit expense
11. Delete expense
0.  Exit
----------------------------------------""")
            choice = input('Choose an option: ').strip()
            if choice == '0':
                print('Goodbye!')
                break
            if choice not in actions:
                print('Choose a number from 0 to 11.')
                continue
            try:
                actions[choice]()
            except (ValueError, OSError, RuntimeError) as exc:
                print(f'Error: {exc}')
