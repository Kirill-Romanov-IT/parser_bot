"""Utility functions: URL parsing, field mapping."""

import re
from urllib.parse import urlparse, parse_qs


def extract_car_id(url: str) -> str | None:
    """Extract car ID from any Encar URL format."""
    parsed = urlparse(url)
    host = parsed.hostname or ""

    if "fem.encar.com" in host:
        match = re.search(r"/cars/detail/(\d+)", parsed.path)
        if match:
            return match.group(1)

    if "encar.com" in host:
        params = parse_qs(parsed.query)
        if "carid" in params:
            return params["carid"][0]

    match = re.search(r"(\d{8})", url)
    if match:
        return match.group(1)

    return None


FUEL_MAP: dict[str, str] = {
    "가솔린": "gasoline",
    "디젤": "diesel",
    "가솔린+전기": "hybrid",
    "플러그인 Hybrid": "hybrid",
    "전기": "electric",
    "LPG": "lpg",
    "가솔린(하이브리드)": "hybrid",
    "디젤(하이브리드)": "hybrid",
    "CNG": "cng",
    "수소": "hydrogen",
}

BODY_MAP: dict[str, str] = {
    "SUV": "SUV",
    "세단": "Sedan",
    "해치백": "Hatchback",
    "왜건": "Wagon",
    "쿠페": "Coupe",
    "컨버터블": "Convertible",
    "밴": "Van",
    "픽업": "Pickup",
    "리무진": "Limousine",
    "스포츠카": "Sports Car",
    "MPV": "MPV",
    "RV": "RV",
}

DAMAGE_STATUS_MAP: dict[str, str] = {
    "X": "replaced",
    "W": "repainted",
    "C": "corrosion",
    "A": "scratch",
    "U": "dent",
    "T": "damage",
}

PART_NAME_MAP: dict[str, str] = {
    "후드": "Hood",
    "프론트 휀더(좌)": "Front Fender (Left)",
    "프론트 휀더(우)": "Front Fender (Right)",
    "프론트 도어(좌)": "Front Door (Left)",
    "프론트 도어(우)": "Front Door (Right)",
    "리어 도어(좌)": "Rear Door (Left)",
    "리어 도어(우)": "Rear Door (Right)",
    "리어 휀더(좌)": "Rear Fender (Left)",
    "리어 휀더(우)": "Rear Fender (Right)",
    "트렁크리드": "Trunk Lid",
    "라디에이터 서포트": "Radiator Support",
    "루프 패널": "Roof Panel",
    "쿼터 패널(좌)": "Quarter Panel (Left)",
    "쿼터 패널(우)": "Quarter Panel (Right)",
    "사이드실 패널(좌)": "Side Sill Panel (Left)",
    "사이드실 패널(우)": "Side Sill Panel (Right)",
    "프론트 패널": "Front Panel",
    "크로스멤버": "Cross Member",
    "인사이드 패널(좌)": "Inside Panel (Left)",
    "인사이드 패널(우)": "Inside Panel (Right)",
    "리어패널": "Rear Panel",
    "트렁크플로어": "Trunk Floor",
    "프론트 휠하우스(좌)": "Front Wheelhouse (Left)",
    "프론트 휠하우스(우)": "Front Wheelhouse (Right)",
    "리어 휠하우스(좌)": "Rear Wheelhouse (Left)",
    "리어 휠하우스(우)": "Rear Wheelhouse (Right)",
    "필러 패널A(좌)": "A-Pillar (Left)",
    "필러 패널A(우)": "A-Pillar (Right)",
    "필러 패널B(좌)": "B-Pillar (Left)",
    "필러 패널B(우)": "B-Pillar (Right)",
    "필러 패널C(좌)": "C-Pillar (Left)",
    "필러 패널C(우)": "C-Pillar (Right)",
    "패키지트레이": "Package Tray",
    "대쉬 패널": "Dash Panel",
    "플로어 패널": "Floor Panel",
}


def map_fuel(korean: str) -> str:
    return FUEL_MAP.get(korean, korean)


def map_body(korean: str) -> str:
    return BODY_MAP.get(korean, korean)


def map_damage_status(code: str) -> str:
    return DAMAGE_STATUS_MAP.get(code, code)


def map_part_name(korean: str) -> str:
    return PART_NAME_MAP.get(korean, korean)


DRIVE_MAP: dict[str, str] = {
    "사륜": "4WD",
    "전륜": "FWD",
    "후륜": "RWD",
    "이륜": "2WD",
    "AWD": "4WD",
    "4WD": "4WD",
    "FWD": "FWD",
    "RWD": "RWD",
    "2WD": "2WD",
}


def map_drive(korean: str) -> str | None:
    return DRIVE_MAP.get(korean)


def extract_drive_from_grade(grade_name: str) -> str | None:
    """Infer drive type from the grade/trim name."""
    lower = grade_name.lower()
    if "xdrive" in lower or "4wd" in lower or "awd" in lower or "4motion" in lower or "4matic" in lower or "quattro" in lower:
        return "4WD"
    if "sdrive" in lower or "rwd" in lower:
        return "RWD"
    if "fwd" in lower or "ff" in lower:
        return "FWD"
    if "2wd" in lower:
        return "2WD"
    return None


def parse_spec_value(part_name: str) -> str | None:
    """Extract value from parenthetical spec string like '출력(489ps)'."""
    match = re.search(r"\((.+?)\)", part_name)
    if match:
        return match.group(1)
    return None


def parse_horsepower(part_name: str) -> int | None:
    """Extract numeric horsepower from string like '출력(489ps)'."""
    match = re.search(r"(\d+)\s*(?:ps|hp|마력)", part_name, re.IGNORECASE)
    if match:
        return int(match.group(1))
    return None


def format_year_month(year_month: str) -> str:
    """Convert '202506' to '2025-06'."""
    if len(year_month) == 6:
        return f"{year_month[:4]}-{year_month[4:]}"
    return year_month
