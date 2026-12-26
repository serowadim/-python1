# Вариант 1

На складе 5 единиц товара A. Резерв уменьшает остаток, отмена возвращает товар. После отмены ID занят, а после отказа его можно использовать снова.

## Запуск

В PowerShell из папки проекта (Python 3.12)

~~~powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
python -m pytest -q
ruff check .
python -m uvicorn app:app
~~~

По умолчанию сервер читает examples/config.json. Чтобы выбрать другой файл, перед запуском задайте $env:APP_CONFIG = "путь к файлу". При перезапуске резервы сбрасываются.

## Проверка через http://127.0.0.1:8000/docs

Для каждого запроса нажмите Try it out, заполните поля и нажмите Execute. Выполняйте по порядку на свежем сервере.

| Метод и путь | Тело запроса | Ожидаемый ответ |
|---|---|---|
| GET /state | — | 200 {"available":{"A":5},"active_ids":[]} |
| POST /reservations | {"id":"r1","sku":"A","quantity":5} | 201 {"id":"r1"} |
| POST /reservations | {"id":"r2","sku":"A","quantity":1} | 409 {"detail":"insufficient_stock"} |
| GET /state | — | 200 {"available":{"A":0},"active_ids":["r1"]} |
| DELETE /reservations/r1 | — | 204 без тела |
| POST /reservations | {"id":"r2","sku":"A","quantity":1} | 201 {"id":"r2"} |
| GET /state | — | 200 {"available":{"A":4},"active_ids":["r2"]} |

## GitHub Actions

При изменении ожидаемого остатка с 5 на 6 тест завершился с ошибкой

- [Проверка с ошибкой](https://github.com/serowadim/-python1/actions/runs/51905085651/job/160477222574?pr=1)
- [Проверка после исправления](https://github.com/serowadim/-python1/actions/runs/51905368897/job/160478111987?pr=1)