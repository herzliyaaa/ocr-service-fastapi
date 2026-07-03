from pydantic import BaseModel


class GuestBillSummary(BaseModel):
    bill_name: str | None = None
    bill_amount: float
    transaction_total: float
    due_date: str | None = None
    transaction_range: str | None = None
    transactions: list[dict]


class GuestSummaryResponse(BaseModel):
    guest_name: str
    total_amount: float
    bills: list[GuestBillSummary]
    transactions: list[dict]