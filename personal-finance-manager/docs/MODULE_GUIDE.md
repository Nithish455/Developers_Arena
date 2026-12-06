# Module guide

1. **main.py**: Creates the app and launches its menu.
2. **expense.py**: A regular Python class with an explicit constructor represents one expense, validates amount/date/category/description, and assigns a unique ID. Decimal avoids binary float money rounding errors.
3. **file_manager.py**: Serializes expenses to CSV, reloads them, creates timestamped copies, and validates backup data before restoring.
4. **utils.py**: Reusable loops for accepting positive amounts and valid dates/months.
5. **reports.py**: Aggregates categories, selects expenses by month, writes monthly CSV reports, and saves a bar chart with Matplotlib.
6. **budgets.py**: Stores monthly budget amounts in a separate CSV.
7. **menu.py**: The FinanceApp class ties all modules together; it owns the menu and saves changes after adding, editing, or deleting expenses.
8. **tests/test_finance.py**: Tests validation, CSV read/write, summaries, reporting, backup/restore, and budgets.

## Suggested learning order

- Day 1: Run main.py and inspect the menu.
- Day 2: Read expense.py and create Expense objects in the Python REPL.
- Day 3: Explore CSV persistence in file_manager.py.
- Day 4: Read utils.py and try invalid inputs.
- Day 5: Study reports.py, totals, and monthly filters.
- Day 6: Study budgets.py and set a budget in the app.
- Day 7: Read menu.py and run automated tests.
