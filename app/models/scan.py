from dataclasses import dataclass
from typing import Any


@dataclass
class Scan:
    id: str | None = None
    raw_texts: list[str] | None = None
    parsed: dict[str, Any] | None = None