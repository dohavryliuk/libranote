"""Бізнес-логіка LibraNote."""
from datetime import date

from .errors import ValidationError
from .models import Book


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
        if len(isbn) not in (10, 13):
            raise ValidationError("ISBN має містити 10 або 13 цифр")
        book = Book(title.strip(), author.strip(), year, isbn)
        return self.repo.add_book(book)
