"""Бізнес-логіка LibraNote."""
from datetime import date, timedelta

from .constants import DEFAULT_LOAN_DAYS, MAX_ACTIVE_LOANS
from .errors import (BookNotFound, BookUnavailable, DuplicateBook, LoanLimitExceeded,
                     LoanNotFound, ValidationError)
from .models import Book, BookStatus, Loan
from .validation import normalize_isbn, validate_loan_days, validate_text, validate_year


class LibraryService:
    def __init__(self, repo):
        self.repo = repo

    def add_book(self, title, author, year, isbn):
        title = validate_text(title, "Назва")
        author = validate_text(author, "Автор")
        year = validate_year(year, date.today())
        isbn = normalize_isbn(isbn)
        if self.repo.find_by_isbn(isbn) is not None:
            raise DuplicateBook(f"Книга з ISBN {isbn} уже є в каталозі")
        return self.repo.add_book(Book(title, author, year, isbn))

    def lend_book(self, book_id, borrower, days=None, today=None):
        if today is None:
            today = date.today()
        book = self.repo.get_book(book_id)
        if book is not None:
            if book.status == BookStatus.AVAILABLE:
                name = validate_text(borrower, "Позичальник")
                if self.repo.count_active_loans(name) < MAX_ACTIVE_LOANS:
                    term = validate_loan_days(days, DEFAULT_LOAN_DAYS)
                    loan = Loan(book_id, name, today, today + timedelta(days=term))
                    saved = self.repo.add_loan(loan)
                    self.repo.set_status(book_id, BookStatus.LOANED)
                    return saved
                else:
                    raise LoanLimitExceeded(f"{name} уже має {MAX_ACTIVE_LOANS} активні позики")
            elif book.status == BookStatus.LOANED:
                raise BookUnavailable("Книга вже видана")
            elif book.status == BookStatus.LOST:
                raise BookUnavailable("Книга позначена як загублена")
            else:
                raise BookUnavailable("Книга недоступна")
        else:
            raise BookNotFound(f"Книгу №{book_id} не знайдено")

    def return_book(self, book_id, today=None):
        if today is None:
            today = date.today()
        loan = self.repo.active_loan_for_book(book_id)
        if loan is None:
            raise LoanNotFound(f"Для книги №{book_id} немає активної позики")
        closed = self.repo.close_loan(loan.id, today)
        self.repo.set_status(book_id, BookStatus.AVAILABLE)
        return closed
