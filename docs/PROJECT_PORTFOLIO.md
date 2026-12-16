# Project Portfolio: LibraNote

## Команда
| Учасник | Роль |
|---------|------|
| Гаврилюк Діана Олегівна | Project Lead / Analyst / Developer / Tester |

## Репозиторій
- GitHub: https://github.com/dohavryliuk/libranote
- CI Status: ![CI Badge](https://github.com/dohavryliuk/libranote/actions/workflows/ci.yml/badge.svg)
- Дошка проєкту: https://github.com/users/dohavryliuk/projects/1

## Артефакти за лабораторними роботами
| ЛР | Тема | Документи/Артефакти | Посилання |
|----|------|---------------------|-----------|
| ЛР1 | Ідея та середовище | Бріф, Бачення, Специфікація v0.1, Команда | docs/ |
| ЛР2 | Вимоги (SRS) | SRS.docx, User_Stories.docx, GitHub Issues | docs/, docs/issues/ |
| ЛР3 | Планування (Agile) | project_plan.docx, діаграма Ганта, Kanban | docs/, docs/diagrams/gantt.png |
| ЛР4 | BPMN | BPMN-діаграма видачі книги | docs/diagrams/ |
| ЛР5 | Архітектура (UML) | Use Case, Class, Sequence | docs/diagrams/ |
| ЛР6 | Розробка (Git) | feature-гілки, Pull Requests, історія комітів | git log |
| ЛР7 | Метрики та рефакторинг | PR з рефакторингом, метрики radon до/після | src/libranote/ |
| ЛР8 | Тестування | test_plan.docx, unit-тести (52), покриття 99 % | docs/, tests/ |
| ЛР9 | CI/CD | GitHub Actions workflow, badge | .github/workflows/ci.yml |

## Ключові рішення проєкту
- SQLite зі стандартної бібліотеки замість зовнішніх залежностей.
- Валідація винесена в окремий модуль validation.py (SRP, CC ≤ 4).
- Годинник передається в сервіс як параметр – тести з фіксованою датою.
- Сховище інкапсульоване в SqliteRepository – його можна замінити без зміни сервісу.
