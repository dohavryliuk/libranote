from libranote.cli import run


def args(db, *rest):
    return ["--db", str(db), *rest]


def test_should_print_added_book_when_add_command_succeeds(tmp_path, capsys):
    code = run(args(tmp_path / "t.db", "add", "Кобзар", "Тарас Шевченко", "1840", "9789660341234"))
    assert code == 0
    assert "Додано: [1] Кобзар" in capsys.readouterr().out


def test_should_return_error_code_when_isbn_is_invalid(tmp_path, capsys):
    code = run(args(tmp_path / "t.db", "add", "Кобзар", "Тарас Шевченко", "1840", "123"))
    assert code == 1
    assert "Помилка" in capsys.readouterr().out


def test_should_lend_and_return_book_when_commands_run_in_sequence(tmp_path, capsys):
    db = tmp_path / "t.db"
    run(args(db, "add", "Кобзар", "Тарас Шевченко", "1840", "9789660341234"))
    assert run(args(db, "lend", "1", "Олег", "--days", "7")) == 0
    assert run(args(db, "return", "1")) == 0
    out = capsys.readouterr().out
    assert "Видано книгу №1 для Олег" in out and "повернено" in out


def test_should_report_error_when_returning_book_that_was_not_lent(tmp_path, capsys):
    db = tmp_path / "t.db"
    run(args(db, "add", "Кобзар", "Тарас Шевченко", "1840", "9789660341234"))
    assert run(args(db, "return", "1")) == 1
