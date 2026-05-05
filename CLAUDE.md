# CLAUDE.md — Encar Parser (Тестовое задание OWI)

## Проект

Парсер одной карточки объявления с корейского автомаркетплейса Encar (fem.encar.com / encar.com).
Telegram-бот как интерфейс. Python. Результат — JSON с данными автомобиля.

## Контекст

Это тестовое задание для заказчика One Way Import (OWI). Цель — доказать, что мы можем стабильно парсить Encar, который активно защищается от автоматического парсинга. Всё остальное (расчёты, БД, курсы валют) — вне скоупа.

## Тестовые URL

1. Обычное объявление: https://fem.encar.com/cars/detail/41453346?listAdvType=share
2. С повреждениями: https://fem.encar.com/cars/detail/41443212?listAdvType=share
3. Лизинг: https://fem.encar.com/cars/detail/41687040?listAdvType=share

## Обязательные поля JSON-ответа

```json
{
  "url": "string",
  "price_krw": "integer",
  "brand": "string",
  "model": "string",
  "engine_cc": "integer",
  "horsepower": "integer | null",
  "fuel_type": "string (gasoline / diesel / hybrid / electric)",
  "drive": "string (2WD / 4WD / FWD / RWD) | null",
  "body_type": "string (SUV / Sedan / Hatchback ...)",
  "first_registration": "string (ГГГГ-ММ)",
  "mileage_km": "integer",
  "is_leasing": "boolean",
  "is_sold_or_pledge": "boolean",
  "damages": "array"
}
```

## Бизнес-логика полей

- `is_leasing`: `true` если перед ценой маркер «리스» или «렌»
- `is_sold_or_pledge`: `true` если цена = 9999 (забронировано/залог)
- `damages`: простой формат — массив строк или объектов `{part, type}`. Пустой массив если повреждений нет. Синий маркер на диаграмме = окрас/шпакля, красный = замена детали
- `horsepower`: если не указано на странице — `null`
- `drive`: если не указано — `null`

## Формат ошибки

```json
{
  "url": "string",
  "error": "string"
}
```

Парсер никогда не падает с исключением — всегда возвращает JSON.

## Техническая разведка (что известно)

### Архитектура Encar
- `fem.encar.com` — фронтенд (React SPA), мобильная/share версия
- `www.encar.com` — основной домен, страница `dc_cardetailview.do?carid=XXXXX`
- Данные подгружаются через JS (client-side rendering)
- robots.txt блокирует ботов

### Защита
- robots.txt запрещает парсинг fem.encar.com
- Возможен Cloudflare или собственный WAF
- Rate limiting — порог неизвестен, нужно определить
- Возможна капча при высокой частоте

### Стратегия парсинга (приоритет)
1. **Reverse API** — открыть страницу в браузере с DevTools, вкладка Network, найти XHR/Fetch запросы которые возвращают данные автомобиля в JSON. Если есть внутренний API — использовать его напрямую через requests/httpx. Это лучший вариант: быстро, стабильно, без headless-браузера
2. **Playwright + stealth** — если API закрыт или требует сложные токены, использовать Playwright с playwright-stealth для рендера страницы и извлечения данных из DOM
3. **Selenium + undetected-chromedriver** — fallback если Playwright не проходит защиту

### Важно при разведке API
- Смотреть Network при загрузке карточки на fem.encar.com и на www.encar.com
- Искать запросы к API типа `/api/`, `/cars/`, `/detail/`, `/vehicle/` которые возвращают JSON
- Проверить какие заголовки и cookies требуются для API
- Попробовать воспроизвести запрос через curl/httpx без браузера

## Структура проекта

```
encar-parser/
├── src/
│   ├── parser.py          # Основной парсер (функция parse_encar(url) -> dict)
│   ├── models.py          # Pydantic-модели ответа
│   └── utils.py           # Извлечение carid из URL, маппинг полей
├── bot/
│   ├── main.py            # Точка входа Telegram-бота
│   └── handlers.py        # Обработчик сообщений
├── results/
│   ├── result_41453346.json
│   ├── result_41443212.json
│   └── result_41687040.json
├── METHOD.md              # Документация метода обхода защиты
├── CLAUDE.md              # Этот файл
├── README.md              # Инструкция запуска
├── requirements.txt
├── .env.example           # BOT_TOKEN=...
└── Dockerfile             # Для деплоя (опционально)
```

## Стек

- Python 3.11+
- httpx или requests (если API-подход)
- playwright + playwright-stealth (если нужен headless)
- pydantic — валидация данных
- aiogram 3.x — Telegram-бот
- beautifulsoup4 / selectolax — парсинг HTML (если нужно)

## Правила кода

- Типизация (type hints) везде
- async/await для IO-операций
- Docstrings на функциях
- Логирование через logging, не print
- Обработка ошибок — всегда возвращать JSON, не крашиться
- Секреты (BOT_TOKEN) через .env, не хардкодить

## Что НЕ делать

- Не использовать сторонние платные API (Carapis, auto-api.com и т.д.)
- Не парсить списки объявлений / поисковую выдачу
- Не делать БД, расчёты, курсы валют
- Не копировать код из открытых репозиториев без понимания
- Не делать парсер который требует ручного обхода капчи
