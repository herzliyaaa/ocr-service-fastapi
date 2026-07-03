from dataclasses import dataclass


@dataclass
class Transaction:
    id: str | None = None
    name: str = ""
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