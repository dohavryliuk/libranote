"""Бізнес-логіка LibraNote."""
from datetime import date, timedelta

from .errors import (BookNotFound, BookUnavailable, DuplicateBook, LoanLimitExceeded,
                     LoanNotFound, ValidationError)
from .models import Book, BookStatus, Loan


class LibraryService:
    def __init__(self, repo):
        self.repo = repo

    def add_book(self, title, author, year, isbn):
        if not title or not title.strip():
            raise ValidationError("Назва книги обов’язкова")
        if len(title) > 200:
            raise ValidationError("Назва задовга (максимум 200 символів)")
        if not author or not author.strip():
            raise ValidationError("Автор обов’язковий")
        if len(author) > 200:
            raise ValidationError("Ім’я автора задовге (максимум 200 символів)")
        if year < 1450 or year > date.today().year:
            raise ValidationError("Рік видання поза допустимим діапазоном")
        isbn = isbn.replace("-", "").replace(" ", "")
        if len(isbn) not in (10, 13) or not isbn[:-1].isdigit():
            raise ValidationError("ISBN має містити 10 або 13 цифр")
        if self.repo.find_by_isbn(isbn) is not None:
            raise DuplicateBook(f"Книга з ISBN {isbn} уже є в каталозі")
        book = Book(title.strip(), author.strip(), year, isbn)
        return self.repo.add_book(book)

    def lend_book(self, book_id, borrower, days=None, today=None):
        if today is None:
            today = date.today()
        book = self.repo.get_book(book_id)
        if book is not None:
            if book.status == BookStatus.AVAILABLE:
                if borrower and borrower.strip():
                    name = borrower.strip()
                    if self.repo.count_active_loans(name) < 3:
                        if days is None:
                            days = 14
                        if days > 0 and days <= 60:
                            loan = Loan(book_id, name, today, today + timedelta(days=days))
                            saved = self.repo.add_loan(loan)
                            self.repo.set_status(book_id, BookStatus.LOANED)
                            return saved
                        else:
                            raise ValidationError("Термін позики має бути від 1 до 60 днів")
                    else:
                        raise LoanLimitExceeded(f"{name} уже має 3 активні позики")
                else:
                    raise ValidationError("Ім’я позичальника обов’язкове")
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
