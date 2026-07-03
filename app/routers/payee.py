from fastapi import APIRouter, HTTPException, status

from app.schemas.payee import PayeeCreate, PayeeOption, PayeeRead
from app.services.payee_service import (
	create_payee,
	delete_payee,
	get_payee,
	list_payees,
	list_payee_options,
	update_payee,
)


router = APIRouter(prefix="/payees", tags=["payees"])


@router.get("", response_model=list[PayeeRead])
def read_payees():
	return list_payees()


@router.get("/options", response_model=list[PayeeOption])
def read_payee_options():
	return list_payee_options()


@router.post("", response_model=PayeeRead, status_code=status.HTTP_201_CREATED)
def add_payee(payload: PayeeCreate):
	return create_payee(payload.model_dump())


@router.get("/{payee_id}", response_model=PayeeRead)
def read_payee(payee_id: str):
	payee = get_payee(payee_id)
	if payee is None:
		raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Payee not found")
	return payee


@router.put("/{payee_id}", response_model=PayeeRead)
def edit_payee(payee_id: str, payload: PayeeCreate):
	payee = update_payee(payee_id, payload.model_dump())
	if payee is None:
		raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Payee not found")
	return payee


@router.delete("/{payee_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_payee(payee_id: str):
	deleted = delete_payee(payee_id)
	if not deleted:
		raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Payee not found")