"""Моделі предметної області."""
from dataclasses import dataclass
from datetime import date
from enum import Enum
from typing import Optional


class BookStatus(str, Enum):
    AVAILABLE = "available"
    LOANED = "loaned"
    LOST = "lost"


@dataclass
class Book:
    title: str
    author: str
    year: int
    isbn: str
    status: BookStatus = BookStatus.AVAILABLE
    id: Optional[int] = None


@dataclass
class Loan:
    book_id: int
    borrower: str
    loaned_on: date
    due_on: date
    returned_on: Optional[date] = None
    id: Optional[int] = None

    def is_overdue(self, today: date) -> bool:
        return self.returned_on is None and today > self.due_on
