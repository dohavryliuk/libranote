from datetime import date

from libranote.models import Book, BookStatus, Loan


def test_should_create_book_as_available_when_status_is_not_given():
    book = Book("Кобзар", "Тарас Шевченко", 1840, "9789660341234")
    assert book.status is BookStatus.AVAILABLE
    assert book.id is None


def test_should_report_overdue_when_due_date_has_passed():
    loan = Loan(1, "Олег", date(2026, 11, 1), date(2026, 11, 15))
    assert loan.is_overdue(date(2026, 11, 16)) is True


def test_should_not_report_overdue_when_book_is_returned():
    loan = Loan(1, "Олег", date(2026, 11, 1), date(2026, 11, 15), returned_on=date(2026, 11, 20))
    assert loan.is_overdue(date(2026, 12, 1)) is False


def test_should_not_report_overdue_when_today_is_the_due_date():
    loan = Loan(1, "Олег", date(2026, 11, 1), date(2026, 11, 15))
    assert loan.is_overdue(date(2026, 11, 15)) is False
