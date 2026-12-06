"""Asks for input until the user enters a valid value."""

from datetime import date
from decimal import Decimal, InvalidOperation


def read_amount(prompt='Amount (₹): '):
    while True:
        try:
            amount = Decimal(input(prompt).strip())
            if amount.is_finite() and amount > 0:
                return amount
        except InvalidOperation:
            pass
        print('Please enter a positive number.')


def read_date(prompt='Date (YYYY-MM-DD, blank=today): '):
    while True:
        value = input(prompt).strip()
        if not value:
            return date.today()
        try:
            return date.fromisoformat(value)
        except ValueError:
            print('Invalid date. Example: 2026-11-11')


def read_month():
    while True:
        value = input('Month (YYYY-MM): ').strip()
        try:
            year, month = map(int, value.split('-'))
            if 1 <= month <= 12 and 1 <= year <= 9999:
                return year, month
        except ValueError:
            pass
        print('Enter a valid month such as 2026-11.')
