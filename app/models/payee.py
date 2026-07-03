from dataclasses import dataclass


@dataclass
class Payee:
    id: str | None = None
    name: str = ""
    color: str | None = None