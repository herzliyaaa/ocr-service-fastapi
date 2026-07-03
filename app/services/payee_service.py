from bson.errors import InvalidId
from bson.objectid import ObjectId
from hashlib import md5

from app.core.database import get_collection


_COLOR_PALETTE = [
    "#4E79A7",
    "#F28E2B",
    "#E15759",
    "#76B7B2",
    "#59A14F",
    "#EDC948",
    "#B07AA1",
    "#FF9DA7",
    "#9C755F",
    "#BAB0AC",
]


def _collection():
    return get_collection("payees")


def _serialize(document):
    if document is None:
        return None

    document["id"] = str(document.pop("_id"))
    return document


def _normalize_color(color: str | None) -> str | None:
    if not color:
        return None

    normalized = color.strip()
    if not normalized.startswith("#"):
        normalized = f"#{normalized}"
    return normalized.upper()


def _default_color(name: str) -> str:
    digest = md5(name.strip().lower().encode("utf-8")).hexdigest()
    return _COLOR_PALETTE[int(digest[:8], 16) % len(_COLOR_PALETTE)]


def list_payees():
    return [_serialize(document) for document in _collection().find().sort("_id", 1)]


def list_payee_options():
    options = []
    for payee in list_payees():
        options.append(
            {
                "label": payee["name"],
                "value": payee["id"],
                "color": payee.get("color"),
            }
        )
    return options


def create_payee(payload: dict):
    payload = dict(payload)
    payload["color"] = _normalize_color(payload.get("color")) or _default_color(payload["name"])
    result = _collection().insert_one(payload)
    return _serialize(_collection().find_one({"_id": result.inserted_id}))


def get_payee(payee_id: str):
    try:
        document = _collection().find_one({"_id": ObjectId(str(payee_id))})
    except (InvalidId, TypeError):
        return None
    return _serialize(document)


def update_payee(payee_id: str, payload: dict):
    payee = get_payee(payee_id)
    if payee is None:
        return None

    payload = dict(payload)
    if "color" in payload:
        payload["color"] = _normalize_color(payload.get("color")) or payee.get("color")

    _collection().update_one({"_id": ObjectId(payee["id"])}, {"$set": payload})
    return get_payee(payee_id)


def delete_payee(payee_id: str):
    payee = get_payee(payee_id)
    if payee is None:
        return False

    result = _collection().delete_one({"_id": ObjectId(payee["id"])})
    return result.deleted_count == 1