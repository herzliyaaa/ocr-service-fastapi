from bson.errors import InvalidId
from bson.objectid import ObjectId

from app.core.database import get_collection


def _collection():
    return get_collection("assignments")


def _serialize(document):
    if document is None:
        return None

    document["id"] = str(document.pop("_id"))
    return document


def list_assignments():
    return [_serialize(document) for document in _collection().find().sort("_id", 1)]


def create_assignment(payload: dict):
    result = _collection().insert_one(payload)
    return _serialize(_collection().find_one({"_id": result.inserted_id}))


def get_assignment(assignment_id: str):
    try:
        document = _collection().find_one({"_id": ObjectId(str(assignment_id))})
    except (InvalidId, TypeError):
        return None
    return _serialize(document)


def update_assignment(assignment_id: str, payload: dict):
    assignment = get_assignment(assignment_id)
    if assignment is None:
        return None

    _collection().update_one({"_id": ObjectId(assignment["id"])}, {"$set": payload})
    return get_assignment(assignment_id)


def delete_assignment(assignment_id: str):
    assignment = get_assignment(assignment_id)
    if assignment is None:
        return False

    result = _collection().delete_one({"_id": ObjectId(assignment["id"])})
    return result.deleted_count == 1