from pydantic import BaseModel, Field


class AssignmentBase(BaseModel):
    name: str


class AssignmentCreate(AssignmentBase):
    pass


class AssignmentRead(AssignmentBase):
    id: str


class AssignmentPayeeCreate(BaseModel):
    payeeId: str
    transactionIds: list[str] = Field(min_length=1)
    payeeName: str | None = None