"""Encar car listing parser. Extracts structured data from Encar API."""

import logging
from typing import Any

import httpx

from src.models import CarData, CarError, Damage
from src.utils import (
    extract_car_id,
    extract_drive_from_grade,
    format_year_month,
    map_body,
    map_damage_status,
    map_drive,
    map_fuel,
    map_part_name,
    parse_horsepower,
    parse_spec_value,
)

logger = logging.getLogger(__name__)

API_BASE = "https://api.encar.com"

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/125.0.0.0 Safari/537.36"
    ),
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "ko-KR,ko;q=0.9,en;q=0.8",
    "Referer": "https://fem.encar.com/",
    "Origin": "https://fem.encar.com",
}


async def _fetch_json(client: httpx.AsyncClient, path: str) -> dict[str, Any] | None:
    """Fetch JSON from API. Returns None on 404."""
    resp = await client.get(f"{API_BASE}{path}")
    if resp.status_code == 404:
        return None
    resp.raise_for_status()
    return resp.json()


def _extract_specs_from_sellingpoint(data: dict[str, Any]) -> dict[str, str | None]:
    """Extract horsepower and drive from sellingpoint uniqueOptionPhotos."""
    specs: dict[str, str | None] = {"horsepower": None, "drive": None}
    for item in data.get("uniqueOptionPhotos", []):
        code = item.get("partCode", "")
        name = item.get("partName", "")
        if code == "SPEC_horsepowerNm":
            specs["horsepower"] = name
        elif code == "SPEC_drivingMethodNm":
            specs["drive"] = name
    return specs


def _parse_damages(inspection: dict[str, Any] | None) -> list[Damage]:
    """Extract damage entries from inspection outers."""
    if not inspection:
        return []

    damages: list[Damage] = []
    for outer in inspection.get("outers", []):
        part_title = outer.get("type", {}).get("title", "Unknown")
        part_en = map_part_name(part_title)

        for status in outer.get("statusTypes", []):
            code = status.get("code", "")
            damage_type = map_damage_status(code)
            damages.append(Damage(part=part_en, type=damage_type))

    return damages


def _determine_leasing(advertisement: dict[str, Any]) -> bool:
    """Check if the listing is a lease/rent vehicle."""
    if advertisement.get("leaseRentInfo") is not None:
        return True
    ad_type = (advertisement.get("advertisementType") or "").upper()
    return "LEASE" in ad_type or "RENT" in ad_type


def _determine_sold_or_pledge(
    price_raw: int, advertisement: dict[str, Any], condition: dict[str, Any]
) -> bool:
    """Check if the car is sold, reserved, or under pledge/seizure."""
    if price_raw == 9999:
        return True

    status = (advertisement.get("status") or "").upper()
    if status in ("SOLD", "EXPIRED", "REMOVED", "RESERVED"):
        return True

    seizing = condition.get("seizing", {})
    pledge_count = seizing.get("pledgeCount") or 0
    seizing_count = seizing.get("seizingCount") or 0
    if pledge_count > 0 or seizing_count > 0:
        return True

    return False


async def parse_encar(url: str) -> dict[str, Any]:
    """Parse an Encar car listing URL and return structured data."""
    try:
        car_id = extract_car_id(url)
        if not car_id:
            return CarError(url=url, error="Could not extract car ID from URL").model_dump()

        logger.info("Parsing car_id=%s from %s", car_id, url)

        async with httpx.AsyncClient(headers=HEADERS, follow_redirects=True, timeout=15) as client:
            vehicle = await _fetch_json(client, f"/v1/readside/vehicle/{car_id}")
            if not vehicle:
                return CarError(url=url, error=f"Car {car_id} not found").model_dump()

            inspection = await _fetch_json(client, f"/v1/readside/inspection/vehicle/{car_id}")
            sellingpoint = await _fetch_json(client, f"/v1/readside/diagnosis/vehicle/{car_id}/sellingpoint")

        category = vehicle.get("category", {})
        spec = vehicle.get("spec", {})
        advertisement = vehicle.get("advertisement", {})
        condition = vehicle.get("condition", {})

        price_raw = advertisement.get("price", 0)
        price_krw = price_raw * 10000

        brand = category.get("manufacturerEnglishName") or category.get("manufacturerName", "")

        model_name = category.get("modelName", "")
        grade_name = category.get("gradeEnglishName") or category.get("gradeName", "")
        model = f"{model_name} {grade_name}".strip()

        fuel_type = map_fuel(spec.get("fuelName", ""))
        body_type = map_body(spec.get("bodyName", ""))

        # Drive and horsepower: prefer sellingpoint API, fallback to grade name inference
        horsepower: int | str = "N/A (no Encar diagnosis)"
        drive: str = extract_drive_from_grade(grade_name) or "N/A (no Encar diagnosis)"

        if sellingpoint:
            sp_specs = _extract_specs_from_sellingpoint(sellingpoint)
            if sp_specs["horsepower"]:
                horsepower = parse_horsepower(sp_specs["horsepower"])
            if sp_specs["drive"]:
                drive_value = parse_spec_value(sp_specs["drive"])
                if drive_value:
                    drive = map_drive(drive_value) or drive

        year_month = category.get("yearMonth", "")
        first_registration = format_year_month(year_month)

        is_leasing = _determine_leasing(advertisement)
        is_sold_or_pledge = _determine_sold_or_pledge(price_raw, advertisement, condition)

        damages = _parse_damages(inspection)

        result = CarData(
            url=url,
            price_krw=price_krw,
            brand=brand,
            model=model,
            engine_cc=spec.get("displacement", 0),
            horsepower=horsepower,
            fuel_type=fuel_type,
            drive=drive,
            body_type=body_type,
            first_registration=first_registration,
            mileage_km=spec.get("mileage", 0),
            is_leasing=is_leasing,
            is_sold_or_pledge=is_sold_or_pledge,
            damages=damages,
        )
        return result.model_dump()

    except httpx.HTTPStatusError as e:
        logger.error("HTTP error for %s: %s", url, e)
        return CarError(url=url, error=f"HTTP {e.response.status_code}: {e.response.reason_phrase}").model_dump()
    except httpx.RequestError as e:
        logger.error("Request error for %s: %s", url, e)
        return CarError(url=url, error=f"Connection error: {e}").model_dump()
    except Exception as e:
        logger.error("Unexpected error for %s: %s", url, e, exc_info=True)
        return CarError(url=url, error=str(e)).model_dump()
