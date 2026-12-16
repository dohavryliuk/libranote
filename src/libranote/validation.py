"""Перевірка вхідних даних."""
from .constants import (ISBN_LENGTHS, MAX_LOAN_DAYS, MAX_TEXT_LENGTH, MIN_PUBLICATION_YEAR)
from .errors import ValidationError


def validate_text(value, field):
    """Повертає обрізаний рядок або кидає ValidationError."""
    text = (value or "").strip()
    if not text:
        raise ValidationError(f"Поле «{field}» обов’язкове")
    if len(text) > MAX_TEXT_LENGTH:
        raise ValidationError(f"Поле «{field}» задовге (максимум {MAX_TEXT_LENGTH} символів)")
    return text


def validate_year(year, today):
    if year < MIN_PUBLICATION_YEAR or year > today.year:
        raise ValidationError("Рік видання поза допустимим діапазоном")
    return year


def normalize_isbn(raw):
    isbn = (raw or "").replace("-", "").replace(" ", "")
    if len(isbn) not in ISBN_LENGTHS or not isbn[:-1].isdigit():
        raise ValidationError("ISBN має містити 10 або 13 цифр")
    return isbn


def validate_loan_days(days, default):
    term = default if days is None else days
    if term < 1 or term > MAX_LOAN_DAYS:
        raise ValidationError(f"Термін позики має бути від 1 до {MAX_LOAN_DAYS} днів")
    return term
