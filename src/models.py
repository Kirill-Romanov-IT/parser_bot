"""Pydantic models for Encar parser output."""

from pydantic import BaseModel


class Damage(BaseModel):
    part: str
    type: str


class CarData(BaseModel):
    url: str
    price_krw: int
    brand: str
    model: str
    engine_cc: int
    horsepower: int | str = "N/A (no Encar diagnosis)"
    fuel_type: str
    drive: str = "N/A (no Encar diagnosis)"
    body_type: str
    first_registration: str
    mileage_km: int
    is_leasing: bool
    is_sold_or_pledge: bool
    damages: list[Damage]


class CarError(BaseModel):
    url: str
    error: str
