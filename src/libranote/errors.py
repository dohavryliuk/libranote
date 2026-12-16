"""Власні винятки застосунку."""


class LibraError(Exception):
    """Базовий виняток LibraNote."""


class ValidationError(LibraError):
    """Некоректні вхідні дані."""


class DuplicateBook(LibraError):
    """Книга з таким ISBN уже є в каталозі."""


class BookNotFound(LibraError):
    """Книгу з таким номером не знайдено."""


class BookUnavailable(LibraError):
    """Книгу зараз неможливо видати."""


class LoanLimitExceeded(LibraError):
    """Позичальник досяг ліміту активних позик."""


class LoanNotFound(LibraError):
    """Для книги немає активної позики."""
