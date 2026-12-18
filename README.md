# 🇩🇪 German Daily Bot

Telegram-бот, который каждый день в 9:00 отправляет немецкую новость  
с A2-версией и 20 словами из Flowise. Запускается локально на твоём компьютере.

---

## ⚡ Быстрый старт (3 шага)

### Шаг 1 — Заполни .env

Скопируй `.env` и заполни:

```
TELEGRAM_TOKEN=7123456789:AAFxxx...    ← от @BotFather
CHAT_ID=123456789                      ← твой ID в Telegram
FLOWISE_URL=https://your-flowise.com/api/v1/prediction/FLOW_ID
```

> **Где найти CHAT_ID?**
> 1. Напиши своему боту любое сообщение
> 2. Открой в браузере: https://api.telegram.org/bot<ТОКЕН>/getUpdates
> 3. Найди "chat":{"id": 123456789} — это и есть твой CHAT_ID

> **Где найти FLOWISE_URL?**
> В Flowise открой свой flow → кнопка API Endpoint (</>)  → скопируй URL из раздела Prediction
> Выглядит так: https://xxx.com/api/v1/prediction/abc-123

---

### Шаг 2 — Запусти бота

**Windows** — двойной клик на start.bat
(при первом запуске автоматически установит зависимости)

**macOS / Linux:**
```bash
chmod +x start.sh
./start.sh
```

---

### Шаг 3 — Проверь работу

Чтобы бот немедленно отправил тестовое сообщение, измени в .env:
```
SEND_ON_START=true
```
Запусти бота — получишь сообщение прямо сейчас. После проверки верни false.

---

## Расписание

По умолчанию бот отправляет сообщение в 9:00 по берлинскому времени.
Изменить в .env:
```
SEND_HOUR=9
SEND_MINUTE=0
TIMEZONE=Europe/Berlin
```

ВАЖНО: компьютер должен быть включён в момент отправки.

---

## Как выглядит сообщение

    Deutsch täglich
    Bundesrat stimmt fur Klimaschutzgesetz
    tagesschau.de

    Originaltext (Normal):
    Der Bundesrat hat heute dem neuen Klimaschutzgesetz zugestimmt...

    A2-Version:
    Deutschland hat ein neues Gesetz. Das Gesetz ist fur das Klima...

    20 neue Worter:
    1. der Bundesrat — Федеральный совет
    2. zustimmen — соглашаться
    ...

---

## Структура файлов

```
german_bot/
├── bot.py              # Основной код бота
├── requirements.txt    # Зависимости Python
├── .env.example        # Шаблон настроек
├── .env                # Твои настройки (создай сам)
├── start.bat           # Запуск на Windows
└── start.sh            # Запуск на macOS/Linux
```

---

## Частые проблемы

Python not found      → Установи Python 3.10+ с python.org
JSONDecodeError       → Flowise вернул не JSON — проверь system prompt
Бот молчит в 9 утра  → Компьютер должен быть включён и бот запущен
401 Unauthorized      → Неверный TELEGRAM_TOKEN
Chat not found        → Неверный CHAT_ID
