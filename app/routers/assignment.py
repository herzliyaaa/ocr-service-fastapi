from fastapi import APIRouter, HTTPException, status

from app.schemas.assignment import AssignmentCreate, AssignmentPayeeCreate, AssignmentRead
from app.schemas.transaction import TransactionRead
from app.services.assignment_service import (
	create_assignment,
	delete_assignment,
	get_assignment,
	list_assignments,
	update_assignment,
)
from app.services.payee_service import get_payee
from app.services.transaction_service import assign_payee_to_transactions


router = APIRouter(prefix="/assignments", tags=["assignments"])


@router.get("", response_model=list[AssignmentRead])
def read_assignments():
	return list_assignments()


@router.post("", response_model=AssignmentRead, status_code=status.HTTP_201_CREATED)
def add_assignment(payload: AssignmentCreate):
	return create_assignment(payload.model_dump())


@router.get("/{assignment_id}", response_model=AssignmentRead)
def read_assignment(assignment_id: str):
	assignment = get_assignment(assignment_id)
	if assignment is None:
		raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Assignment not found")
	return assignment


@router.put("/{assignment_id}", response_model=AssignmentRead)
def edit_assignment(assignment_id: str, payload: AssignmentCreate):
	assignment = update_assignment(assignment_id, payload.model_dump())
	if assignment is None:
		raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Assignment not found")
	return assignment


@router.delete("/{assignment_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_assignment(assignment_id: str):
	deleted = delete_assignment(assignment_id)
	if not deleted:
		raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Assignment not found")


@router.post("/transactions", response_model=list[TransactionRead])
def assign_payee_transactions(payload: AssignmentPayeeCreate):
	payee = get_payee(payload.payeeId)
	if payee is None:
		raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Payee not found")

	updated_transactions = assign_payee_to_transactions(
		payload.transactionIds,
		payload.payeeId,
		payload.payeeName or payee.get("name"),
	)

	if not updated_transactions:
		raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No matching transactions found")

	return updated_transactions