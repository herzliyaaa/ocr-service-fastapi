from pydantic import BaseModel, Field


class BillBase(BaseModel):
	billName: str
	billAmount: str | None = None
	dueDate: str | None = None
	transactionRange: str | None = None
	transactionIds: list[str] = Field(default_factory=list)
	status: str = "unpaid"


class BillCreate(BillBase):
	pass


class BillRead(BillBase):
	id: str
	scanIds: list[str] = Field(default_factory=list)
	transactionCount: int = 0
	transactionTotal: float = 0.0
	remainingBalance: float = 0.0
	source: str | None = None


class BillStatusUpdate(BaseModel):
	status: str