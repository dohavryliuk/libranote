"""Сховище даних на SQLite."""
import sqlite3
from typing import Optional

from .models import Book, BookStatus

SCHEMA = """
CREATE TABLE IF NOT EXISTS books (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    title   TEXT NOT NULL,
    author  TEXT NOT NULL,
    year    INTEGER NOT NULL,
    isbn    TEXT NOT NULL UNIQUE,
    status  TEXT NOT NULL
);
"""


class SqliteRepository:
    def __init__(self, path=":memory:"):
        self._conn = sqlite3.connect(path)
        self._conn.row_factory = sqlite3.Row
        self._conn.executescript(SCHEMA)

    def add_book(self, book: Book) -> Book:
        cur = self._conn.execute(
            "INSERT INTO books (title, author, year, isbn, status) VALUES (?, ?, ?, ?, ?)",
            (book.title, book.author, book.year, book.isbn, book.status.value),
        )
        self._conn.commit()
        book.id = cur.lastrowid
        return book

    def get_book(self, book_id: int) -> Optional[Book]:
        row = self._conn.execute("SELECT * FROM books WHERE id = ?", (book_id,)).fetchone()
        if row is None:
            return None
        return Book(row["title"], row["author"], row["year"], row["isbn"],
                    BookStatus(row["status"]), row["id"])

    def find_by_isbn(self, isbn: str) -> Optional[Book]:
        row = self._conn.execute("SELECT * FROM books WHERE isbn = ?", (isbn,)).fetchone()
        if row is None:
            return None
        return Book(row["title"], row["author"], row["year"], row["isbn"],
                    BookStatus(row["status"]), row["id"])

    def close(self):
        self._conn.close()
