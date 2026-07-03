from __future__ import annotations

from bson.errors import InvalidId
from bson.objectid import ObjectId

from app.core.database import get_collection
from app.services.transaction_service import list_transactions_by_ids


def _collection():
	return get_collection("bills")


def _serialize(document):
	if document is None:
		return None

	document["id"] = str(document.pop("_id"))
	return document


def _hydrate_bill(document):
	if document is None:
		return None

	from app.services.transaction_service import list_transactions_by_filters

	bill_name = document.get("billName")
	transactions = list_transactions_by_filters(bill_name=bill_name) if bill_name else []
	transaction_ids = [transaction["id"] for transaction in transactions]
	transaction_total = sum(_parse_money(transaction.get("amount")) for transaction in transactions)
	remaining_balance = _parse_money(document.get("billAmount")) - transaction_total
	status = document.get("status") or "unpaid"

	updated_payload = {
		"transactionIds": transaction_ids,
		"transactionCount": len(transaction_ids),
		"transactionTotal": transaction_total,
		"remainingBalance": remaining_balance,
		"status": status,
	}
	_collection().update_one({"_id": document["_id"]}, {"$set": updated_payload})
	document.update(updated_payload)
	return _serialize(document)


def _parse_money(value: str | None) -> float:
	if not value:
		return 0.0

	cleaned = value.replace("+", "").replace("P", "").replace(",", "").strip()
	try:
		return float(cleaned)
	except ValueError:
		return 0.0


def _build_bill_payload(payload: dict, scan_id: str | None = None, source: str | None = None):
	transaction_ids = list(dict.fromkeys(payload.get("transactionIds", [])))
	transactions = list_transactions_by_ids(transaction_ids) if transaction_ids else []
	transaction_total = sum(_parse_money(transaction.get("amount")) for transaction in transactions)
	bill_amount = payload.get("billAmount")
	parsed_bill_amount = _parse_money(bill_amount)
	remaining_balance = parsed_bill_amount - transaction_total
	status = payload.get("status") or "unpaid"

	return {
		"billName": payload["billName"],
		"billAmount": bill_amount,
		"dueDate": payload.get("dueDate"),
		"transactionRange": payload.get("transactionRange"),
		"transactionIds": transaction_ids,
		"scanIds": [scan_id] if scan_id else list(dict.fromkeys(payload.get("scanIds", []))),
		"transactionCount": len(transaction_ids),
		"transactionTotal": transaction_total,
		"remainingBalance": remaining_balance,
		"status": status,
		"source": source or payload.get("source"),
	}


def list_bills():
	return [_hydrate_bill(document) for document in _collection().find().sort("_id", 1)]


def get_bill(bill_id: str):
	try:
		document = _collection().find_one({"_id": ObjectId(str(bill_id))})
	except (InvalidId, TypeError):
		return None
	return _hydrate_bill(document)


def get_bill_by_name(bill_name: str):
	document = _collection().find_one({"billName": bill_name})
	return _hydrate_bill(document)


def upsert_bill(payload: dict, scan_id: str | None = None, source: str | None = None):
	if not payload.get("billName"):
		return None

	bill_payload = _build_bill_payload(payload, scan_id=scan_id, source=source)
	existing = _collection().find_one({"billName": bill_payload["billName"]})

	if existing is None:
		result = _collection().insert_one(bill_payload)
		return _serialize(_collection().find_one({"_id": result.inserted_id}))

	merged_scan_ids = list(dict.fromkeys((existing.get("scanIds") or []) + bill_payload.get("scanIds", [])))
	merged_transaction_ids = list(dict.fromkeys((existing.get("transactionIds") or []) + bill_payload.get("transactionIds", [])))
	merged_payload = {
		**bill_payload,
		"scanIds": merged_scan_ids,
		"transactionIds": merged_transaction_ids,
		"transactionCount": len(merged_transaction_ids),
		"status": existing.get("status") or bill_payload.get("status") or "unpaid",
	}
	_collection().update_one({"_id": existing["_id"]}, {"$set": merged_payload})
	return get_bill_by_name(bill_payload["billName"])


def create_bill(payload: dict):
	return upsert_bill(payload, source="manual")


def refresh_bill_by_name(bill_name: str):
	bill = get_bill_by_name(bill_name)
	if bill is None:
		return None

	from app.services.transaction_service import list_transactions_by_filters

	transactions = list_transactions_by_filters(bill_name=bill_name)
	transaction_ids = [transaction["id"] for transaction in transactions]
	transaction_total = sum(_parse_money(transaction.get("amount")) for transaction in transactions)
	remaining_balance = _parse_money(bill.get("billAmount")) - transaction_total
	updated_payload = {
		"transactionIds": transaction_ids,
		"transactionCount": len(transaction_ids),
		"transactionTotal": transaction_total,
		"remainingBalance": remaining_balance,
	}

	_collection().update_one({"_id": ObjectId(bill["id"])}, {"$set": updated_payload})
	return get_bill_by_name(bill_name)


def add_transactions_to_bill(bill_id: str, transaction_ids: list[str]):
	bill = get_bill(bill_id)
	if bill is None:
		return None

	merged_transaction_ids = list(dict.fromkeys((bill.get("transactionIds") or []) + transaction_ids))
	transactions = list_transactions_by_ids(merged_transaction_ids) if merged_transaction_ids else []
	transaction_total = sum(_parse_money(transaction.get("amount")) for transaction in transactions)
	remaining_balance = _parse_money(bill.get("billAmount")) - transaction_total
	updated_payload = {
		"transactionIds": merged_transaction_ids,
		"transactionCount": len(merged_transaction_ids),
		"transactionTotal": transaction_total,
		"remainingBalance": remaining_balance,
		"status": bill.get("status") or "unpaid",
	}

	_collection().update_one({"_id": ObjectId(bill["id"])}, {"$set": updated_payload})
	return get_bill(bill_id)


def update_bill_status(bill_id: str, status: str):
	bill = get_bill(bill_id)
	if bill is None:
		return None

	normalized_status = status.strip().lower()
	if normalized_status not in {"paid", "unpaid"}:
		return None

	_collection().update_one({"_id": ObjectId(bill["id"])}, {"$set": {"status": normalized_status}})
	return get_bill(bill_id)


def sync_bills_from_scans(scans: list[dict]):
	updated_bills = []
	for scan in scans:
		parsed = scan.get("parsed") or {}
		transaction_ids = scan.get("transaction_ids", [])
		bill_payload = {
			"billName": parsed.get("billName"),
			"billAmount": parsed.get("billAmount"),
			"dueDate": parsed.get("dueDate"),
			"transactionRange": parsed.get("transactionRange"),
			"transactionIds": transaction_ids,
			"status": "unpaid",
		}
		bill = upsert_bill(bill_payload, scan_id=scan.get("id"), source="auto")
		if bill is not None:
			updated_bills.append(bill)
	return updated_bills


def backfill_bill_statuses():
	_collection().update_many({"status": {"$exists": False}}, {"$set": {"status": "unpaid"}})
