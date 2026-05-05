"""Telegram bot message handlers."""

import json
import logging
import re

from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import Message

from src.parser import parse_encar

logger = logging.getLogger(__name__)
router = Router()

ENCAR_URL_PATTERN = re.compile(
    r"https?://(?:www\.)?(?:fem\.)?encar\.com/\S+"
)

START_TEXT = (
    "Encar Parser Bot\n\n"
    "Send me a link to an Encar car listing and I'll extract the vehicle data.\n\n"
    "Supported URL formats:\n"
    "- https://fem.encar.com/cars/detail/XXXXX\n"
    "- https://www.encar.com/dc/dc_cardetailview.do?carid=XXXXX"
)


@router.message(CommandStart())
async def cmd_start(message: Message) -> None:
    await message.answer(START_TEXT)


@router.message()
async def handle_message(message: Message) -> None:
    text = (message.text or "").strip()
    if not text:
        return

    match = ENCAR_URL_PATTERN.search(text)
    if not match:
        await message.answer("Please send a valid Encar URL (fem.encar.com or encar.com).")
        return

    url = match.group(0)
    await message.answer("Parsing...")

    result = await parse_encar(url)

    response_text = f"```json\n{json.dumps(result, indent=2, ensure_ascii=False)}\n```"
    await message.answer(response_text, parse_mode="Markdown")
