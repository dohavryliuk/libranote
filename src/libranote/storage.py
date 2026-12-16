"""Сховище даних на SQLite."""
import sqlite3
from datetime import date
from typing import Optional

from .models import Book, BookStatus, Loan

SCHEMA = """
CREATE TABLE IF NOT EXISTS books (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    title   TEXT NOT NULL,
    author  TEXT NOT NULL,
    year    INTEGER NOT NULL,
    isbn    TEXT NOT NULL UNIQUE,
    status  TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS loans (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    book_id     INTEGER NOT NULL REFERENCES books(id),
    borrower    TEXT NOT NULL,
    loaned_on   TEXT NOT NULL,
    due_on      TEXT NOT NULL,
    returned_on TEXT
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

    def set_status(self, book_id: int, status: BookStatus) -> None:
        self._conn.execute("UPDATE books SET status = ? WHERE id = ?", (status.value, book_id))
        self._conn.commit()

    def add_loan(self, loan: Loan) -> Loan:
        cur = self._conn.execute(
            "INSERT INTO loans (book_id, borrower, loaned_on, due_on) VALUES (?, ?, ?, ?)",
            (loan.book_id, loan.borrower, loan.loaned_on.isoformat(), loan.due_on.isoformat()),
        )
        self._conn.commit()
        loan.id = cur.lastrowid
        return loan

    def active_loan_for_book(self, book_id: int) -> Optional[Loan]:
        row = self._conn.execute(
            "SELECT * FROM loans WHERE book_id = ? AND returned_on IS NULL", (book_id,)
        ).fetchone()
        if row is None:
            return None
        return Loan(row["book_id"], row["borrower"], date.fromisoformat(row["loaned_on"]),
                    date.fromisoformat(row["due_on"]), None, row["id"])

    def count_active_loans(self, borrower: str) -> int:
        row = self._conn.execute(
            "SELECT COUNT(*) AS n FROM loans WHERE borrower = ? AND returned_on IS NULL",
            (borrower,),
        ).fetchone()
        return row["n"]

    def close_loan(self, loan_id: int, returned_on: date) -> Loan:
        self._conn.execute("UPDATE loans SET returned_on = ? WHERE id = ?",
                           (returned_on.isoformat(), loan_id))
        self._conn.commit()
        row = self._conn.execute("SELECT * FROM loans WHERE id = ?", (loan_id,)).fetchone()
        return Loan(row["book_id"], row["borrower"], date.fromisoformat(row["loaned_on"]),
                    date.fromisoformat(row["due_on"]), date.fromisoformat(row["returned_on"]), row["id"])

    def close(self):
        self._conn.close()
