from datetime import date

import pytest

from libranote.service import LibraryService
from libranote.storage import SqliteRepository

TODAY = date(2026, 12, 10)


@pytest.fixture
def repo():
    repository = SqliteRepository(":memory:")
    yield repository
    repository.close()


@pytest.fixture
def service(repo):
    return LibraryService(repo, clock=lambda: TODAY)


@pytest.fixture
def book(service):
    return service.add_book("Кобзар", "Тарас Шевченко", 1840, "978-966-03-4123-4")
