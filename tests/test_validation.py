from datetime import date

import pytest

from libranote.errors import ValidationError
from libranote.validation import (normalize_isbn, validate_loan_days, validate_text,
                                  validate_year)

TODAY = date(2026, 12, 10)


def test_should_strip_spaces_when_text_is_valid():
    # Arrange
    raw = "  Кобзар  "
    # Act
    result = validate_text(raw, "Назва")
    # Assert
    assert result == "Кобзар"


@pytest.mark.parametrize("raw", ["", "   ", None])
def test_should_raise_validation_error_when_text_is_blank(raw):
    with pytest.raises(ValidationError):
        validate_text(raw, "Назва")


def test_should_raise_validation_error_when_text_is_too_long():
    with pytest.raises(ValidationError, match="задовге"):
        validate_text("а" * 201, "Назва")


def test_should_accept_text_of_maximum_length():
    assert len(validate_text("а" * 200, "Назва")) == 200


@pytest.mark.parametrize("year", [1450, 2026])
def test_should_accept_year_when_it_is_on_the_boundary(year):
    assert validate_year(year, TODAY) == year


@pytest.mark.parametrize("year", [1449, 2027, 0, -5])
def test_should_raise_validation_error_when_year_is_out_of_range(year):
    with pytest.raises(ValidationError):
        validate_year(year, TODAY)


def test_should_remove_separators_when_isbn_is_formatted():
    assert normalize_isbn("978-966-03-4123-4") == "9789660341234"


def test_should_accept_isbn10_when_it_has_ten_digits():
    assert normalize_isbn("0 306 40615 2") == "0306406152"


@pytest.mark.parametrize("raw", ["123", "97896603412ab", "", None])
def test_should_raise_validation_error_when_isbn_is_malformed(raw):
    with pytest.raises(ValidationError):
        normalize_isbn(raw)


def test_should_use_default_term_when_days_is_not_given():
    assert validate_loan_days(None, 14) == 14


@pytest.mark.parametrize("days", [1, 60])
def test_should_accept_loan_term_when_it_is_on_the_boundary(days):
    assert validate_loan_days(days, 14) == days


@pytest.mark.parametrize("days", [0, 61, -3])
def test_should_raise_validation_error_when_loan_term_is_out_of_range(days):
    with pytest.raises(ValidationError):
        validate_loan_days(days, 14)
