from bson.errors import InvalidId
from bson.objectid import ObjectId

from app.core.database import get_collection


def _collection():
    return get_collection("transactions")


def _serialize(document):
    if document is None:
        return None

    document["id"] = str(document.pop("_id"))
    return document


def list_transactions():
    return [_serialize(document) for document in _collection().find().sort("_id", 1)]


def list_transactions_by_assignee(assignee: str):
    query = {"assignee": assignee}
    return [_serialize(document) for document in _collection().find(query).sort("_id", 1)]


def list_transactions_by_filters(payee_name: str | None = None, bill_name: str | None = None):
    query = {}

    if payee_name:
        query["payeeName"] = payee_name

    if bill_name:
        query["billName"] = bill_name

    return [_serialize(document) for document in _collection().find(query).sort("_id", 1)]


def create_transaction(payload: dict):
    result = _collection().insert_one(payload)
    created_transaction = _serialize(_collection().find_one({"_id": result.inserted_id}))

    bill_name = created_transaction.get("billName") if created_transaction else None
    if bill_name:
        from app.services.bill_service import refresh_bill_by_name

        refresh_bill_by_name(bill_name)

    return created_transaction


def assign_payee_to_transactions(transaction_ids: list[str], payee_id: str, payee_name: str | None = None):
    updated_transactions = []
    payload = {"payeeId": payee_id, "payeeName": payee_name}

    for transaction_id in transaction_ids:
        transaction = get_transaction(transaction_id)
        if transaction is None:
            continue

        updated_transaction = update_transaction(transaction_id, payload)
        if updated_transaction is not None:
            updated_transactions.append(updated_transaction)

    return updated_transactions


def list_transactions_by_ids(transaction_ids: list[str]):
    object_ids = []
    for transaction_id in transaction_ids:
        try:
            object_ids.append(ObjectId(str(transaction_id)))
        except (InvalidId, TypeError):
            continue

    if not object_ids:
        return []

    return [_serialize(document) for document in _collection().find({"_id": {"$in": object_ids}}).sort("_id", 1)]


def get_transaction(transaction_id: str):
    try:
        document = _collection().find_one({"_id": ObjectId(str(transaction_id))})
    except (InvalidId, TypeError):
        return None
    return _serialize(document)


def update_transaction(transaction_id: str, payload: dict):
    transaction = get_transaction(transaction_id)
    if transaction is None:
        return None

    previous_bill_name = transaction.get("billName")
    _collection().update_one({"_id": ObjectId(transaction["id"])}, {"$set": payload})
    updated_transaction = get_transaction(transaction_id)

    if previous_bill_name:
        from app.services.bill_service import refresh_bill_by_name

        refresh_bill_by_name(previous_bill_name)

    updated_bill_name = updated_transaction.get("billName") if updated_transaction else None
    if updated_bill_name and updated_bill_name != previous_bill_name:
        from app.services.bill_service import refresh_bill_by_name

        refresh_bill_by_name(updated_bill_name)

    return updated_transaction


def delete_transaction(transaction_id: str):
    transaction = get_transaction(transaction_id)
    if transaction is None:
        return False

    bill_name = transaction.get("billName")
    result = _collection().delete_one({"_id": ObjectId(transaction["id"])})

    if bill_name and result.deleted_count == 1:
        from app.services.bill_service import refresh_bill_by_name

        refresh_bill_by_name(bill_name)

    return result.deleted_count == 1