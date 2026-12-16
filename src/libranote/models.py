"""Моделі предметної області."""
from dataclasses import dataclass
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
