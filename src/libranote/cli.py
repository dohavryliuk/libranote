"""Командний рядок LibraNote."""
import argparse

from .errors import LibraError
from .service import LibraryService
from .storage import SqliteRepository


def build_parser():
    parser = argparse.ArgumentParser(prog="libranote", description="Облік домашньої бібліотеки")
    parser.add_argument("--db", default="libranote.db", help="шлях до файлу бази даних")
    sub = parser.add_subparsers(dest="command", required=True)
    add = sub.add_parser("add", help="додати книгу до каталогу")
    add.add_argument("title")
    add.add_argument("author")
    add.add_argument("year", type=int)
    add.add_argument("isbn")
    lend = sub.add_parser("lend", help="видати книгу позичальнику")
    lend.add_argument("book_id", type=int)
    lend.add_argument("borrower")
    lend.add_argument("--days", type=int, default=None, help="термін позики в днях")
    ret = sub.add_parser("return", help="прийняти книгу назад")
    ret.add_argument("book_id", type=int)
    return parser


def run(argv=None):
    args = build_parser().parse_args(argv)
    repo = SqliteRepository(args.db)
    service = LibraryService(repo)
    try:
        if args.command == "add":
            book = service.add_book(args.title, args.author, args.year, args.isbn)
            print(f"Додано: [{book.id}] {book.title} – {book.author} ({book.year})")
        elif args.command == "lend":
            loan = service.lend_book(args.book_id, args.borrower, args.days)
            print(f"Видано книгу №{loan.book_id} для {loan.borrower} до {loan.due_on.isoformat()}")
        elif args.command == "return":
            loan = service.return_book(args.book_id)
            print(f"Книгу №{loan.book_id} повернено {loan.returned_on.isoformat()}")
    except LibraError as err:
        print(f"Помилка: {err}")
        return 1
    finally:
        repo.close()
    return 0


def main():
    raise SystemExit(run())
