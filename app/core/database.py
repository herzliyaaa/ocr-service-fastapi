from pymongo import MongoClient

from app.core.config import settings


_client = MongoClient(settings.mongo_uri, serverSelectionTimeoutMS=5000) if settings.mongo_uri else None


def get_client() -> MongoClient:
    if _client is None:
        raise RuntimeError("MongoDB connection string is not configured.")
    return _client


def get_database():
    return get_client()[settings.database_name]


def get_collection(name: str):
    return get_database()[name]


def init_database():
    database = get_database()
    database.command("ping")
    return database


def get_database_url() -> str:
    return settings.mongo_uri


def get_db():
    return get_database()