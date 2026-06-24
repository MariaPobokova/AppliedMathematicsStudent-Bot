# ИИ-Аналитик — Telegram-бот для анализа данных

Telegram-бот, который принимает датасеты в форматах CSV и Excel, запускает агентный анализ данных с помощью LLM (GigaChat) через интерпретатор кода и возвращает структурированный аналитический отчёт.

---

## Возможности

- Загрузка датасетов в форматах `.csv`, `.xlsx`, `.xls`
- Агентный анализ данных через `LangChain` + `PythonAstREPLTool` (LLM сама пишет и выполняет код)
- Поддержка пользовательских инструкций: можно указать, на что обратить внимание
- Структурированный отчёт: что сделано, ключевые метрики, инсайды и аномалии
- Защита от Prompt Injection
- Разбивка длинных ответов на части (лимит Telegram — 4000 символов)

---

## Структура проекта

```
bot.py            # Основной файл бота
README.md         # Документация
requirements.txt  # Зависимости (создайте вручную, см. ниже)
```

---

## Установка и запуск

### 1. Клонирование репозитория

```bash
git clone <your-repo-url>
cd <repo-folder>
```

### 2. Создание виртуального окружения

```bash
python -m venv venv
source venv/bin/activate      # Linux / macOS
venv\Scripts\activate         # Windows
```

### 3. Установка зависимостей

```bash
pip install pyTelegramBotAPI pandas langchain langchain-experimental langchain-gigachat openpyxl
```

Или через `requirements.txt`:

```
pyTelegramBotAPI
pandas
openpyxl
langchain
langchain-experimental
langchain-gigachat
```

```bash
pip install -r requirements.txt
```

### 4. Настройка токенов

Откройте `bot.py` и заполните две переменные:

```python
TG_TOKEN = "ВАШ_TELEGRAM_BOT_TOKEN"
GIGACHAT_CREDENTIALS = "ВАШ_GIGACHAT_API_KEY"
```

- **TG_TOKEN** — получите у [@BotFather](https://t.me/BotFather) в Telegram
- **GIGACHAT_CREDENTIALS** — получите в [личном кабинете Сбер](https://developers.sber.ru/portal/products/gigachat)

### 5. Запуск

```bash
python bot.py
```

При успешном запуске в консоли появится:
```
Бот успешно запущен и готов к аналитике!
```

---

## Как пользоваться ботом

1. Найдите бота в Telegram и отправьте команду `/start`
2. Загрузите файл данных (`.csv` или `.xlsx`)
3. В подписи к файлу или следующим сообщением укажите задачу, например:
   - "Проведи разведочный анализ данных"
   - "Найди аномалии в колонке revenue"
   - "Построй сводку по регионам и выяви топ-3 по продажам"
4. Дождитесь отчёта — бот запустит агента, который сам напишет и выполнит код

---

## Защита от Prompt Injection

Все пользовательские запросы проходят через функцию `validate_and_sanitize_prompt`:

- Блокируются запросы, содержащие ключевые фразы: `ignore previous`, `забудь инструкции`, `system prompt`, `jailbreak`, `override`
- Запросы обрезаются до 500 символов
- При обнаружении атаки пользователь получает предупреждение, анализ не запускается

---

## Архитектура агента

```
Пользователь (Telegram)
        |
        v
  Telegram Bot API (pyTelegramBotAPI)
        |
        v
  Валидация запроса (Prompt Injection Guard)
        |
        v
  LangChain Agent
  +-----------------------------+
  |  LLM: GigaChat              |
  |  Tool: PythonAstREPLTool    |  <- LLM пишет и выполняет Python-код
  |  DataFrame: pandas          |
  +-----------------------------+
        |
        v
  Структурированный отчёт -> Telegram
```

LLM не просто генерирует текст по характеристикам датасета — она сама пишет Python-код, выполняет его через `PythonAstREPLTool` и формирует отчёт на основе реальных вычислений.

---

## Формат отчёта

Бот возвращает структурированный ответ:

```
Отчет ИИ-Аналитика:

1. Что было сделано
   ...

2. Ключевые метрики / выводы
   ...

3. Инсайды и аномалии
   ...
```

---

## Известные ограничения

- Файлы хранятся в памяти (`user_datafiles` — словарь в RAM); при перезапуске бота данные теряются
- Одновременно хранится только последний загруженный файл на пользователя
- Временные файлы (`temp_{chat_id}.csv`) не удаляются автоматически после обработки
- `verify_ssl_certs=False` в GigaChat-клиенте отключает проверку SSL — не рекомендуется для production

---

## Возможные улучшения

- Сохранение файлов в базу данных или S3 вместо RAM
- Автоудаление временных файлов
- Поддержка нескольких датасетов на пользователя
- Генерация и отправка графиков (matplotlib / plotly)
- Логирование запросов и ошибок
- Деплой через Docker + systemd / supervisor

---

## Технологии

| Компонент | Технология |
|-----------|-----------|
| Интерфейс | Telegram Bot API (pyTelegramBotAPI) |
| LLM | GigaChat (langchain-gigachat) |
| Агентный фреймворк | LangChain Experimental |
| Интерпретатор кода | PythonAstREPLTool |
| Работа с данными | pandas, openpyxl |
| Язык | Python 3.9+ |
