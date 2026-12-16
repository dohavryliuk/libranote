import pytest

from libranote.errors import (BookNotFound, BookUnavailable, DuplicateBook, LoanLimitExceeded,
                              LoanNotFound, ValidationError)
from libranote.models import BookStatus


def test_should_save_trimmed_book_when_data_is_valid(service):
    saved = service.add_book("  Кобзар ", "Тарас Шевченко", 1840, "978-966-03-4123-4")
    assert (saved.id, saved.title, saved.isbn) == (1, "Кобзар", "9789660341234")


def test_should_raise_duplicate_book_when_isbn_already_exists(service, book):
    with pytest.raises(DuplicateBook):
        service.add_book("Інше", "Автор", 2000, "9789660341234")


def test_should_raise_validation_error_when_author_is_missing(service):
    with pytest.raises(ValidationError):
        service.add_book("Кобзар", "", 1840, "9789660341234")


def test_should_mark_book_loaned_when_it_is_lent(service, repo, book):
    loan = service.lend_book(book.id, "Олег")
    assert loan.due_on.isoformat() == "2026-12-24"
    assert repo.get_book(book.id).status is BookStatus.LOANED


def test_should_use_custom_term_when_days_are_given(service, book):
    loan = service.lend_book(book.id, "Олег", days=30)
    assert loan.due_on.isoformat() == "2027-01-09"


def test_should_raise_book_not_found_when_book_id_is_unknown(service):
    with pytest.raises(BookNotFound):
        service.lend_book(42, "Олег")


def test_should_raise_book_unavailable_when_book_is_already_loaned(service, book):
    service.lend_book(book.id, "Олег")
    with pytest.raises(BookUnavailable, match="вже видана"):
        service.lend_book(book.id, "Іра")


def test_should_raise_book_unavailable_when_book_is_lost(service, repo, book):
    repo.set_status(book.id, BookStatus.LOST)
    with pytest.raises(BookUnavailable, match="загублена"):
        service.lend_book(book.id, "Олег")


def test_should_raise_validation_error_when_borrower_is_blank(service, book):
    with pytest.raises(ValidationError):
        service.lend_book(book.id, "  ")


def test_should_raise_limit_exceeded_when_borrower_has_three_loans(service):
    for number in range(3):
        item = service.add_book(f"Книга {number}", "Автор", 2000, f"97800000000{number}0")
        service.lend_book(item.id, "Олег")
    extra = service.add_book("Четверта", "Автор", 2001, "9780000000099")
    with pytest.raises(LoanLimitExceeded):
        service.lend_book(extra.id, "Олег")


def test_should_allow_fourth_loan_when_other_borrower_asks(service):
    for number in range(3):
        item = service.add_book(f"Книга {number}", "Автор", 2000, f"97800000000{number}0")
        service.lend_book(item.id, "Олег")
    extra = service.add_book("Четверта", "Автор", 2001, "9780000000099")
    assert service.lend_book(extra.id, "Іра").borrower == "Іра"


def test_should_make_book_available_when_it_is_returned(service, repo, book):
    service.lend_book(book.id, "Олег")
    closed = service.return_book(book.id)
    assert closed.returned_on.isoformat() == "2026-12-10"
    assert repo.get_book(book.id).status is BookStatus.AVAILABLE


def test_should_raise_loan_not_found_when_book_was_not_lent(service, book):
    with pytest.raises(LoanNotFound):
        service.return_book(book.id)
