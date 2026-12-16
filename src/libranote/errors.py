"""Власні винятки застосунку."""


class LibraError(Exception):
    """Базовий виняток LibraNote."""


class ValidationError(LibraError):
    """Некоректні вхідні дані."""


class DuplicateBook(LibraError):
    """Книга з таким ISBN уже є в каталозі."""
