![CI](https://github.com/dohavryliuk/libranote/actions/workflows/ci.yml/badge.svg)

# LibraNote

Консольний застосунок для обліку домашньої бібліотеки: каталог книг, видача друзям
і контроль повернення. Навчальний наскрізний проєкт з дисципліни «Інженерія
програмного забезпечення».

## Статус

Проєкт у розробці. Поточний спринт – Sprint 1.

## Використання

Команди запускають з каталогу `src`:

```
cd src
python -m libranote add "Кобзар" "Тарас Шевченко" 1840 978-966-03-4123-4
python -m libranote lend 1 Олег --days 14
python -m libranote return 1
```

## Architecture

- [BPMN: видача книги читачеві](docs/diagrams/bpmn_lend_book.png)
- [UML Use Case](docs/diagrams/use_case.png)
- [UML Class](docs/diagrams/class_diagram.png)
- [UML Sequence: видача книги](docs/diagrams/sequence_lend_book.png)

## Тестування

```
pip install -r requirements.txt
python -m pytest --cov=libranote
```
