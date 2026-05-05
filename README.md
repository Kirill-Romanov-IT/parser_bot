# Encar Parser

Parser for individual car listings on [Encar](https://fem.encar.com) — the largest Korean used car marketplace.

Extracts structured car data (price, brand, model, specs, damage history) from a listing URL and returns JSON. Includes a Telegram bot interface.

## Installation

```bash
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

pip install -r requirements.txt
```

## Standalone parser

```python
import asyncio
from src.parser import parse_encar

result = asyncio.run(parse_encar("https://fem.encar.com/cars/detail/41453346"))
print(result)
```

Or run the test script:

```bash
python test_parser.py
```

Results are saved to `results/`.

## Telegram bot

1. Create a bot via [@BotFather](https://t.me/BotFather)
2. Copy `.env.example` to `.env` and set your token:
   ```
   BOT_TOKEN=123456:ABC-DEF...
   ```
3. Run the bot:
   ```bash
   python -m bot.main
   ```
4. Send a link like `https://fem.encar.com/cars/detail/41453346` to the bot

## Supported URL formats

- `https://fem.encar.com/cars/detail/XXXXX`
- `https://fem.encar.com/cars/detail/XXXXX?listAdvType=share`
- `https://www.encar.com/dc/dc_cardetailview.do?carid=XXXXX`

## Output format

```json
{
  "url": "https://fem.encar.com/cars/detail/41453346",
  "price_krw": 103000000,
  "brand": "BMW",
  "model": "X5 (G05) xDrive 50e xLine",
  "engine_cc": 2998,
  "horsepower": null,
  "fuel_type": "hybrid",
  "drive": "4WD",
  "body_type": "SUV",
  "first_registration": "2025-06",
  "mileage_km": 20798,
  "is_leasing": false,
  "is_sold_or_pledge": false,
  "damages": []
}
```

On error:

```json
{
  "url": "...",
  "error": "description"
}
```

## Project structure

```
├── src/
│   ├── parser.py    # Core parser (parse_encar function)
│   ├── models.py    # Pydantic response models
│   └── utils.py     # URL extraction, field mapping
├── bot/
│   ├── main.py      # Bot entry point
│   └── handlers.py  # Message handlers
├── results/         # Test run outputs
├── discovery/       # API reconnaissance data
├── METHOD.md        # Technical approach documentation
└── CLAUDE.md        # Task specification
```
