from datetime import date

from libranote.models import Book, BookStatus, Loan
from libranote.storage import SqliteRepository


def make_book(isbn="9789660341234"):
    return Book("Кобзар", "Тарас Шевченко", 1840, isbn)


def test_should_assign_id_when_book_is_saved(repo):
    saved = repo.add_book(make_book())
    assert saved.id == 1


def test_should_return_none_when_book_does_not_exist(repo):
    assert repo.get_book(99) is None


def test_should_find_book_by_isbn_when_it_was_saved(repo):
    repo.add_book(make_book())
    found = repo.find_by_isbn("9789660341234")
    assert found is not None and found.title == "Кобзар"


def test_should_persist_status_when_it_is_changed(repo):
    saved = repo.add_book(make_book())
    repo.set_status(saved.id, BookStatus.LOST)
    assert repo.get_book(saved.id).status is BookStatus.LOST


def test_should_count_only_active_loans_when_some_are_returned(repo):
    saved = repo.add_book(make_book())
    first = repo.add_loan(Loan(saved.id, "Олег", date(2026, 12, 1), date(2026, 12, 15)))
    repo.add_loan(Loan(saved.id, "Олег", date(2026, 12, 2), date(2026, 12, 16)))
    repo.close_loan(first.id, date(2026, 12, 5))
    assert repo.count_active_loans("Олег") == 1


def test_should_return_closed_loan_with_date_when_loan_is_closed(repo):
    saved = repo.add_book(make_book())
    loan = repo.add_loan(Loan(saved.id, "Олег", date(2026, 12, 1), date(2026, 12, 15)))
    closed = repo.close_loan(loan.id, date(2026, 12, 6))
    assert closed.returned_on == date(2026, 12, 6)
    assert repo.active_loan_for_book(saved.id) is None


def test_should_keep_data_when_database_is_reopened(tmp_path):
    path = str(tmp_path / "lib.db")
    first = SqliteRepository(path)
    first.add_book(make_book())
    first.close()
    second = SqliteRepository(path)
    assert second.find_by_isbn("9789660341234") is not None
    second.close()
