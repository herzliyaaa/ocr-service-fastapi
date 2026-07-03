from fastapi import APIRouter, HTTPException, Query, status

from app.schemas.transaction import (
	TransactionBillSummaryResponse,
	TransactionCreate,
	TransactionListResponse,
	TransactionRead,
)
from app.services.transaction_service import (
	create_transaction,
	delete_transaction,
	get_transaction,
	list_transactions,
	list_transactions_by_filters,
	update_transaction,
)
from app.services.scan_service import _parse_money


router = APIRouter(prefix="/transactions", tags=["transactions"])


@router.get("", response_model=list[TransactionRead] | TransactionListResponse)
def read_transactions(
	payee_name: str | None = Query(default=None, alias="payeeName", description="Filter transactions by payee name"),
	bill_name: str | None = Query(default=None, alias="billName", description="Filter transactions by bill name"),
):
	if payee_name or bill_name:
		transactions = list_transactions_by_filters(payee_name=payee_name, bill_name=bill_name)
		return {
			"payeeName": payee_name or (transactions[0].get("payeeName") if transactions else None),
			"billName": bill_name or (transactions[0].get("billName") if transactions else None),
			"totalAmount": sum(_parse_money(transaction.get("amount")) for transaction in transactions),
			"itemCount": len(transactions),
			"transactions": transactions,
		}
	return list_transactions()


@router.get("/summary", response_model=TransactionBillSummaryResponse)
def read_transaction_summary(
	payee_name: str | None = Query(default=None, alias="payeeName", description="Filter summary by payee name"),
	bill_name: str | None = Query(default=None, alias="billName", description="Filter summary by bill name"),
):
	transactions = list_transactions_by_filters(payee_name=payee_name, bill_name=bill_name)
	bill_amount = _parse_money(transactions[0].get("billAmount")) if transactions else 0.0
	transaction_total = sum(_parse_money(transaction.get("amount")) for transaction in transactions)
	transaction_count = len(transactions)

	return {
		"payeeName": payee_name or (transactions[0].get("payeeName") if transactions else None),
		"billName": bill_name or (transactions[0].get("billName") if transactions else None),
		"bill_amount": bill_amount,
		"assigned_total_amount": transaction_total,
		"transaction_count": transaction_count,
		"transaction_total": transaction_total,
		"remaining_balance": bill_amount - transaction_total,
		"transactions": transactions,
	}


@router.post("", response_model=TransactionRead, status_code=status.HTTP_201_CREATED)
def add_transaction(payload: TransactionCreate):
	return create_transaction(payload.model_dump())


@router.get("/{transaction_id}", response_model=TransactionRead)
def read_transaction(transaction_id: str):
	transaction = get_transaction(transaction_id)
	if transaction is None:
		raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Transaction not found")
	return transaction


@router.put("/{transaction_id}", response_model=TransactionRead)
def edit_transaction(transaction_id: str, payload: TransactionCreate):
	transaction = update_transaction(transaction_id, payload.model_dump())
	if transaction is None:
		raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Transaction not found")
	return transaction


@router.delete("/{transaction_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_transaction(transaction_id: str):
	deleted = delete_transaction(transaction_id)
	if not deleted:
		raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Transaction not found")