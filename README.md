# Telegram Group Message Parser — @producthackers

Парсит все сообщения из группы [t.me/producthackers](https://t.me/producthackers) начиная с **1 февраля 2026 года** и сохраняет их в таблицу CSV / Excel.

## Столбцы в таблице

| Столбец        | Описание                                  |
|----------------|-------------------------------------------|
| `date`         | Дата и время сообщения (UTC)              |
| `sender_name`  | Полное имя отправителя                    |
| `username`     | Никнейм (@username)                       |
| `profile_link` | Ссылка на профиль                         |
| `message_text` | Текст сообщения                           |
| `message_id`   | ID сообщения                              |
| `message_link` | Прямая ссылка на сообщение                |

## Установка

```bash
pip install -r requirements.txt
```

## Получение Telegram API-ключей

1. Зайдите на <https://my.telegram.org>
2. Войдите по номеру телефона
3. Перейдите в **API development tools**
4. Создайте новое приложение и скопируйте `api_id` и `api_hash`

## Запуск

```bash
export TG_API_ID=123456
export TG_API_HASH=abcdef1234567890abcdef1234567890

python parse_telegram.py
```

При первом запуске Telegram попросит ввести номер телефона и код подтверждения — это нужно для авторизации клиента.

## Результаты

После выполнения в текущей папке появятся файлы:

- `producthackers_messages.csv` — таблица в формате CSV (UTF-8 BOM, совместима с Excel)
- `producthackers_messages.xlsx` — Excel-файл с форматированием, гиперссылками и фиксированной шапкой
- `tg_session.session` — файл сессии Telethon (не публикуйте его)

## Примечания

- Скрипт использует [Telethon](https://github.com/LonamiWebs/Telethon) — официальный MTProto-клиент.
- Для публичной группы `@producthackers` авторизованный аккаунт **должен состоять в группе** (или группа должна быть публичной — достаточно быть авторизованным пользователем).
- Парсинг идёт в хронологическом порядке, прогресс выводится каждые 100 сообщений.
