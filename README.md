# Кухни Островский

Публичный сайт и CMS запускаются командой `python mebel.py` или через Docker.
Переменные среды приложения — `DATABASE_URL` (внутренний PostgreSQL 17),
`ADMIN_LOGIN`, `ADMIN_PASSWORD`, `PORT` (по умолчанию 8080).
При подключении используется приватная сеть без TLS. Внешний доступ к базе не требуется.

До первого запуска выполните [проверенный перенос данных](MIGRATION_POSTGRES.md).
Без подтверждённого переноса контента, фотографий и закрытых записей запуск остановится.
Старые ключи хранилища приложению не нужны.

## Проверки

- `python -m pip install -r requirements.txt`
- `python -m unittest discover -s tests -v`
- `node --check admin.js`
- `python scripts/check_mobile.py` при наличии Python Playwright и Google Chrome.

Интеграционный тест запускается в GitHub Actions с отдельным PostgreSQL 17.
Не указывайте рабочую базу в OSTROVSKY_TEST_DB. Тест создаёт таблицы в пустой базе.
