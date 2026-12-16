"""Бізнес-логіка LibraNote."""
from datetime import date, timedelta

from .constants import DEFAULT_LOAN_DAYS, MAX_ACTIVE_LOANS
from .errors import (BookNotFound, BookUnavailable, DuplicateBook, LoanLimitExceeded,
                     LoanNotFound)
from .models import Book, BookStatus, Loan
from .validation import normalize_isbn, validate_loan_days, validate_text, validate_year

UNAVAILABLE_MESSAGES = {
    BookStatus.LOANED: "Книга вже видана",
    BookStatus.LOST: "Книга позначена як загублена",
}


class LibraryService:
    def __init__(self, repo, clock=date.today):
        self.repo = repo
        self._clock = clock

    def add_book(self, title, author, year, isbn):
        title = validate_text(title, "Назва")
        author = validate_text(author, "Автор")
        year = validate_year(year, self._clock())
        isbn = normalize_isbn(isbn)
        if self.repo.find_by_isbn(isbn) is not None:
            raise DuplicateBook(f"Книга з ISBN {isbn} уже є в каталозі")
        return self.repo.add_book(Book(title, author, year, isbn))

    def lend_book(self, book_id, borrower, days=None):
        book = self._get_book(book_id)
        self._ensure_available(book)
        name = validate_text(borrower, "Позичальник")
        if self.repo.count_active_loans(name) >= MAX_ACTIVE_LOANS:
            raise LoanLimitExceeded(f"{name} уже має {MAX_ACTIVE_LOANS} активні позики")
        term = validate_loan_days(days, DEFAULT_LOAN_DAYS)
        today = self._clock()
        loan = self.repo.add_loan(Loan(book_id, name, today, today + timedelta(days=term)))
        self.repo.set_status(book_id, BookStatus.LOANED)
        return loan

    def return_book(self, book_id):
        loan = self.repo.active_loan_for_book(book_id)
        if loan is None:
            raise LoanNotFound(f"Для книги №{book_id} немає активної позики")
        closed = self.repo.close_loan(loan.id, self._clock())
        self.repo.set_status(book_id, BookStatus.AVAILABLE)
        return closed

    def _get_book(self, book_id):
        book = self.repo.get_book(book_id)
        if book is None:
            raise BookNotFound(f"Книгу №{book_id} не знайдено")
        return book

    @staticmethod
    def _ensure_available(book):
        if book.status != BookStatus.AVAILABLE:
            raise BookUnavailable(UNAVAILABLE_MESSAGES.get(book.status, "Книга недоступна"))
