from pydantic import BaseModel


class ParsedItem(BaseModel):
    name: str
    price: str
    installment: str | None = None


class ParsedCategories(BaseModel):
    BNPL: list[ParsedItem] = []
    Installment: list[ParsedItem] = []


class ParsedScan(BaseModel):
    billName: str | None = None
    billAmount: str | None = None
    dueDate: str | None = None
    transactionRange: str | None = None
    categories: ParsedCategories


class OCRResultPayload(BaseModel):
    parsed: ParsedScan
    raw: list[str]


class ScanSaveResponse(BaseModel):
    scan_id: str
    transaction_ids: list[str]
    saved_transactions: int


class ScanSummaryResponse(BaseModel):
    scan_id: str
    bill_name: str | None = None
    bill_amount: float
    transaction_total: float
    remaining_balance: float
    totals_by_assignee: dict[str, float]
    transactions: list[dict]
    scan: dict