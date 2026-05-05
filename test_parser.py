"""Test the parser against all three test URLs from CLAUDE.md."""

import asyncio
import json
import logging
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

from src.parser import parse_encar

TEST_URLS = [
    "https://fem.encar.com/cars/detail/41453346?listAdvType=share",
    "https://fem.encar.com/cars/detail/41443212?listAdvType=share",
    "https://fem.encar.com/cars/detail/41687040?listAdvType=share",
]


async def main():
    for url in TEST_URLS:
        print(f"\n{'='*60}")
        print(f"URL: {url}")
        print(f"{'='*60}")

        result = await parse_encar(url)
        print(json.dumps(result, indent=2, ensure_ascii=False))

        # Save to results/
        car_id = url.split("/detail/")[1].split("?")[0]
        filepath = f"results/result_{car_id}.json"
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        print(f"\nSaved to {filepath}")


if __name__ == "__main__":
    asyncio.run(main())
