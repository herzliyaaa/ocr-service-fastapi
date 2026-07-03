from bson.errors import InvalidId
from bson.objectid import ObjectId

from app.core.database import get_collection
from app.services.bill_service import upsert_bill
from app.services.transaction_service import create_transaction, list_transactions_by_ids


def _collection():
    return get_collection("scans")


def _serialize(document):
    if document is None:
        return None

    document["id"] = str(document.pop("_id"))
    return document


def list_scans():
    return [_serialize(document) for document in _collection().find().sort("_id", 1)]


def get_scan(scan_id: str):
    try:
        document = _collection().find_one({"_id": ObjectId(str(scan_id))})
    except (InvalidId, TypeError):
        return None
    return _serialize(document)


def create_scan(payload: dict):
    result = _collection().insert_one(payload)
    return _serialize(_collection().find_one({"_id": result.inserted_id}))


def save_ocr_result(payload: dict):
    parsed = payload["parsed"]
    categories = parsed.get("categories", {})

    transaction_ids: list[str] = []
    saved_transactions: list[dict] = []

    for category_name in ("BNPL", "Installment"):
        for item in categories.get(category_name, []):
            transaction_payload = {
                "name": item["name"],
                "amount": item["price"],
                "installment": item.get("installment"),
                "assignee": item.get("assignee"),
                "category": category_name,
                "billName": parsed.get("billName"),
                "billAmount": parsed.get("billAmount"),
                "dueDate": parsed.get("dueDate"),
                "transactionRange": parsed.get("transactionRange"),
            }
            created = create_transaction(transaction_payload)
            transaction_ids.append(created["id"])
            saved_transactions.append(created)

    scan_document = {
        "parsed": parsed,
        "raw": payload.get("raw", []),
        "transaction_ids": transaction_ids,
        "saved_transactions": len(transaction_ids),
    }
    scan = create_scan(scan_document)
    upsert_bill(
        {
            "billName": parsed.get("billName"),
            "billAmount": parsed.get("billAmount"),
            "dueDate": parsed.get("dueDate"),
            "transactionRange": parsed.get("transactionRange"),
            "transactionIds": transaction_ids,
        },
        scan_id=scan["id"],
        source="auto",
    )

    return {
        "scan_id": scan["id"],
        "transaction_ids": transaction_ids,
        "saved_transactions": len(transaction_ids),
        "transactions": saved_transactions,
        "scan": scan,
    }


def _parse_money(value: str | None) -> float:
    if not value:
        return 0.0

    cleaned = value.replace("+", "").replace("P", "").replace(",", "").strip()
    try:
        return float(cleaned)
    except ValueError:
        return 0.0


def summarize_scan(scan_id: str):
    scan = get_scan(scan_id)
    if scan is None:
        return None

    transactions = list_transactions_by_ids(scan.get("transaction_ids", []))
    totals_by_assignee: dict[str, float] = {}
    total_amount = 0.0

    for transaction in transactions:
        amount = _parse_money(transaction.get("amount"))
        total_amount += amount
        assignee = transaction.get("assignee") or "Unassigned"
        totals_by_assignee[assignee] = totals_by_assignee.get(assignee, 0.0) + amount

    bill_amount = _parse_money(scan.get("parsed", {}).get("billAmount"))

    return {
        "scan_id": scan["id"],
        "bill_name": scan.get("parsed", {}).get("billName"),
        "bill_amount": bill_amount,
        "transaction_total": total_amount,
        "remaining_balance": bill_amount - total_amount,
        "totals_by_assignee": totals_by_assignee,
        "transactions": transactions,
        "scan": scan,
    }