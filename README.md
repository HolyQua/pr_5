# Практическое занятие №5. Автоматический QA (pytest, линтеры, форматеры)

**Цель:** настроить среду автоматического контроля качества Python-проекта: тесты на pytest, линтеры и форматтеры (black, isort, flake8), их автоматический запуск перед коммитом через pre-commit.

**Среда:** Python 3.9.13, Windows 11 + Git Bash, pytest 8.4.2, pytest-cov 7.1.0.

## Структура проекта

```
pr_5/
├── src/
│   └── main.py             # FastAPI-приложение QA Demo
├── tests/
│   └── test_main.py        # 10 тестов
├── pyproject.toml          # конфиги black, isort, pytest
├── .flake8                 # конфиг flake8
├── .pre-commit-config.yaml # хуки pre-commit
├── .gitignore              # venv/, __pycache__/, htmlcov/, *.log
└── htmlcov/index.html      # HTML-отчёт покрытия (не коммитится)
```

## Эндпоинты приложения

| Метод | Путь | Назначение | Код |
|---|---|---|---|
| GET | `/` | приветствие `{"message": "Hello, QA!"}` | 200 |
| POST | `/items/` | создать товар | 201 |
| POST | `/items/` (дубликат) | товар уже существует | 400 |
| GET | `/items/{name}` | получить товар | 200 / 404 |
| GET | `/items/` | список всех товаров | 200 |
| **DELETE** | `/items/{name}` | удалить товар (**Задание 1**) | 200 / 404 |

## Конфигурация инструментов

**`pyproject.toml`:**

```toml
[tool.black]
line-length = 88
target-version = ["py310"]

[tool.isort]
profile = "black"
line_length = 88
multi_line_output = 3

[tool.pytest.ini_options]
testpaths = ["tests"]
python_files = ["test_*.py"]
python_functions = ["test_*"]
addopts = "-v --tb=short"
pythonpath = ["."]
```

`pythonpath = ["."]` — добавка к методичке: без неё импорт `from src.main import app` в тестах не работает (`ModuleNotFoundError`).

**`.flake8`:**

```ini
[flake8]
max-line-length = 88
extend-ignore = E203, W503
exclude = .git,__pycache__,build,dist,.venv,venv
```

`E203`, `W503` отключены, потому что конфликтуют с black (black ставит пробел перед `:` в срезах намеренно).

## Тесты

Всего **10 тестов**:

| Тест | Что проверяет |
|---|---|
| `test_root` | `GET /` → 200 и `{"message": "Hello, QA!"}` |
| `test_create_item[item_data0-...Laptop...]` | параметризованный (**Задание 3**), Laptop |
| `test_create_item[item_data1-...Phone...]` | параметризованный, Phone |
| `test_create_item[item_data2-...Tablet...]` | параметризованный, Tablet |
| `test_create_duplicate_item` | 400 при повторном создании |
| `test_get_item` | 200 и данные товара |
| `test_get_non_existent_item` | 404 и `detail: "Item not found"` |
| `test_get_all_items` | список из 2 элементов |
| **`test_delete_item`** | успешное удаление + 404 после (**Задание 1**) |
| **`test_delete_non_existent_item`** | 404 при удалении несуществующего (**Задание 1**) |

Фикстура `@pytest.fixture(autouse=True) clean_db` очищает `items_db` до и после каждого теста — тесты самодостаточны и не зависят от порядка запуска.

## Результат `pytest`

```
tests/test_main.py::test_root PASSED                                     [ 10%]
tests/test_main.py::test_create_item[item_data0-Item Laptop created] PASSED [ 20%]
tests/test_main.py::test_create_item[item_data1-Item Phone created] PASSED [ 30%]
tests/test_main.py::test_create_item[item_data2-Item Tablet created] PASSED [ 40%]
tests/test_main.py::test_create_duplicate_item PASSED                    [ 50%]
tests/test_main.py::test_get_item PASSED                                 [ 60%]
tests/test_main.py::test_get_non_existent_item PASSED                    [ 70%]
tests/test_main.py::test_get_all_items PASSED                            [ 80%]
tests/test_main.py::test_delete_item PASSED                              [ 90%]
tests/test_main.py::test_delete_non_existent_item PASSED                 [100%]

============================= 10 passed in 0.50s ==============================
```

## Покрытие кода (`pytest --cov=src`)

```
Name          Stmts   Miss  Cover   Missing
-------------------------------------------
src\main.py      31      0   100%
-------------------------------------------
TOTAL            31      0   100%
```

**100% покрытие** достигнуто потому, что все ветки кода проверены тестами — включая обработку ошибок (400 при дубликате, 404 при отсутствии/удалении несуществующего).

HTML-отчёт: `htmlcov/index.html`.

## pre-commit

Хуки в `.pre-commit-config.yaml`:

- `end-of-file-fixer`, `check-added-large-files`, `trailing-whitespace`, **`check-json`** (**Задание 2**) — из `pre-commit-hooks`;
- `black` — автоформатирование;
- `isort` — сортировка импортов;
- `flake8` — линтинг.

**Результат второго прогона `pre-commit run --all-files` (все зелёные):**

```
fix end of files.........................................................Passed
check for added large files..............................................Passed
trim trailing whitespace.................................................Passed
check json...........................................(no files to check)Skipped
black....................................................................Passed
isort (python)...........................................................Passed
flake8...................................................................Passed
```

`check-json` — `Skipped` (нет `.json` файлов в проекте). Это **не ошибка**: хук запускается только на `*.json` и сейчас не нашёл что проверять. При появлении любого JSON-файла хук автоматически включится.

При коммите pre-commit срабатывает автоматически — в логе `git commit` видно, что хуки запускаются и **не пропускают** коммит с «плохим» кодом.

## Выполненные задания

**Задание 1. Эндпоинт DELETE с тестами.**

Добавлен `DELETE /items/{name}` в `src/main.py` и два теста:

- `test_delete_item` — создаёт Laptop, удаляет, проверяет `200` и сообщение `"Item Laptop deleted"`, затем `GET /items/Laptop` возвращает `404`;
- `test_delete_non_existent_item` — `DELETE /items/Nope` → `404 "Item not found"`.

**Задание 2. Дополнительные хуки pre-commit.**

- `isort` уже был в базовом конфиге (методичка) — оставлен;
- добавлен `check-json` из `pre-commit-hooks` — проверяет валидность всех `*.json` файлов.

**Задание 3. Параметризованный тест.**

`test_create_item` переписан на `@pytest.mark.parametrize` с тремя наборами данных (Laptop/Phone/Tablet). В выводе pytest видно **три** запуска: `test_create_item[item_data0-...]`, `[item_data1-...]`, `[item_data2-...]`.

## Запуск

```bash
# активировать venv
source venv/Scripts/activate

# тесты
pytest

# покрытие
pytest --cov=src --cov-report=term-missing --cov-report=html -q

# хуки вручную
pre-commit run --all-files
```

## Вывод

Настроен полный цикл автоматического QA для Python-проекта:

- **тестирование** — 10 тестов pytest, все проходят за 0.50 с;
- **покрытие** — 100% по `src/main.py` (31 оператор, 0 непокрытых);
- **форматирование** — black + isort, автоматически;
- **линтинг** — flake8 без замечаний;
- **автоматизация** — pre-commit запускает всё перечисленное при каждом `git commit`;
- **задания 1–3** выполнены: DELETE-эндпоинт с тестами, `check-json` хук, параметризованный тест.

Полученные навыки: написание unit-тестов с `TestClient`, параметризация через `@pytest.mark.parametrize`, использование фикстур, настройка `pyproject.toml`/`.flake8`/`.pre-commit-config.yaml`, измерение покрытия через `pytest-cov`, интеграция линтеров и форматтеров в git-хуки.
