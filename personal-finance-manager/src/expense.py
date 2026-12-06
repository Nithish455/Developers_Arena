"""Defines and validates an individual expense."""

from datetime import date as Date
from decimal import Decimal, InvalidOperation
from uuid import uuid4


class Expense:
    """One spending record, including its unique ID."""

    def __init__(self, amount, category, date, description, id=""):
        self.amount = amount
        self.category = category
        self.date = date
        self.description = description
        self.id = id

        # Decimal keeps money calculations accurate to two decimal places.
        try:
            self.amount = Decimal(str(self.amount)).quantize(Decimal('0.01'))
        except (InvalidOperation, ValueError) as exc:
            raise ValueError('Amount must be a valid number') from exc
        if not self.amount.is_finite() or self.amount <= 0:
            raise ValueError('Amount must be positive and finite')
        if isinstance(self.date, str):
            self.date = Date.fromisoformat(self.date)
        if not isinstance(self.date, Date):
            raise ValueError('Date must be YYYY-MM-DD')
        self.category = self.category.strip()
        self.description = self.description.strip()
        if not self.category:
            raise ValueError('Category is required')
        if not self.description:
            raise ValueError('Description is required')
        self.id = self.id or uuid4().hex

    def __str__(self):
        return f'{self.id[:8]} | {self.date} | {self.category} | ₹{self.amount:,.2f} | {self.description}'
