# Personal Finance Manager

This is a small Python application for keeping track of everyday spending. You can add expenses, check where your money goes, set a monthly budget and save reports. The program runs in the terminal and stores records in CSV files.

## Setup

Requires Python 3.10+.

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
```

On Windows, `py` may be used instead of `python`.

## Features

1. Add expense
2. View expenses
3. Category summary
4. Monthly report
5. Search expenses
6. Set monthly budget
7. Create category chart
8. Backup expenses
9. Restore expenses
10. Edit expense
11. Delete expense
0. Exit

Expenses are saved to `data/expenses.csv`; monthly budgets to `data/budgets.csv`. The application uses Indian rupees (₹) for display. Reports and PNG charts go to `reports/`, and expense backups go to `backups/`. **Budget records are not included in expense backup/restore.**

## Tests

```bash
python -m pytest -q
```

## Sample data

`data/sample_expenses.csv` is demo data. To try it, copy it to `data/expenses.csv` before starting the app. Never commit your personal expense records.

## Project structure

- `main.py`: application entry point
- `src/expense.py`: Expense class with an explicit constructor and validation
- `src/file_manager.py`: CSV persistence and backup/restore
- `src/menu.py`: interactive user interface and application flow
- `src/reports.py`: aggregation, report export, and chart creation
- `src/budgets.py`: budget persistence
- `src/utils.py`: input parsing helpers
- `tests/`: automated tests
- `docs/`: learning notes

## Limitations

This is a single-user local learning project, not a bank-connected app. CSV files are not encrypted and concurrent edits are not supported. Back up sensitive records securely. For production, add authentication, database transactions, encryption, and stronger restore safeguards.

## Reading the code

Start with `main.py`, then read `src/expense.py` and `src/menu.py`. The remaining modules handle storage, validation and reports. The code uses descriptive names and straightforward loops where practical.
