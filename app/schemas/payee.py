from pydantic import BaseModel, Field


class PayeeBase(BaseModel):
    name: str
    color: str | None = Field(
        default=None,
        pattern=r"^#[0-9A-Fa-f]{6}$",
        description="Optional hex color used to visually distinguish payees.",
        examples=["#FFAA00", "#4E79A7", "#E15759", "#76B7B2", "#59A14F"],
    )


class PayeeCreate(PayeeBase):
    pass


class PayeeRead(PayeeBase):
    id: str


class PayeeOption(BaseModel):
    label: str
    value: str
    color: str | None = None