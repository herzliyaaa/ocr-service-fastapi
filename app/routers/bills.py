from fastapi import APIRouter, HTTPException, status

from app.schemas.bill import BillCreate, BillRead, BillStatusUpdate
from pydantic import BaseModel, Field

from app.services.bill_service import add_transactions_to_bill, create_bill, get_bill, list_bills, update_bill_status


class BillTransactionsCreate(BaseModel):
	transactionIds: list[str] = Field(min_length=1)


router = APIRouter(prefix="/bills", tags=["bills"])


@router.get("", response_model=list[BillRead])
def read_bills():
	return list_bills()


@router.post("", response_model=BillRead, status_code=status.HTTP_201_CREATED)
def add_bill(payload: BillCreate):
	bill = create_bill(payload.model_dump())
	if bill is None:
		raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="billName is required")
	return bill


@router.get("/{bill_id}", response_model=BillRead)
def read_bill(bill_id: str):
	bill = get_bill(bill_id)
	if bill is None:
		raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Bill not found")
	return bill


@router.post("/{bill_id}/transactions", response_model=BillRead)
def add_bill_transactions(bill_id: str, payload: BillTransactionsCreate):
	bill = add_transactions_to_bill(bill_id, payload.transactionIds)
	if bill is None:
		raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Bill not found")
	return bill


@router.put("/{bill_id}/status", response_model=BillRead)
def edit_bill_status(bill_id: str, payload: BillStatusUpdate):
	bill = update_bill_status(bill_id, payload.status)
	if bill is None:
		raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Status must be paid or unpaid")
	return bill