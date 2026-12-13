# mgimo_automatization
matches Google Sheets with Yandex Forms

Сервис принимает ответы Яндекс Форм через `POST /webhook` и добавляет их в Google Таблицу.

## Настройка

1. Установите зависимости командой `python3 -m pip install -r requirements.txt`.
2. Задайте `SPREADSHEET_ID` в окружении. Это часть адреса Google Таблицы между `/d/` и следующим `/`.
3. Поместите файл ключа сервисного аккаунта рядом с `server.py` под именем `credentials.json` или укажите его путь в переменной `CREDENTIALS_PATH`. У сервисного аккаунта должен быть доступ на редактирование таблицы.
4. Запустите сервис командой `PORT=8000 python3 server.py`.
