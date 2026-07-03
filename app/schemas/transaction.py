from pydantic import BaseModel


class TransactionBase(BaseModel):
    name: str
    amount: str | None = None
    installment: str | None = None
    assignee: str | None = None
    payeeId: str | None = None
    payeeName: str | None = None
    category: str | None = None
    billName: str | None = None
    billAmount: str | None = None
    dueDate: str | None = None
    transactionRange: str | None = None


class TransactionCreate(TransactionBase):
    pass


class TransactionRead(TransactionBase):
    id: str
    

class TransactionListResponse(BaseModel):
    payeeName: str | None = None
    billName: str | None = None
    totalAmount: float
    itemCount: int
    transactions: list[TransactionRead]


class TransactionBillSummaryResponse(BaseModel):
    payeeName: str | None = None
    billName: str | None = None
    bill_amount: float
    assigned_total_amount: float
    transaction_count: int
    transaction_total: float
    remaining_balance: float
    transactions: list[dict]