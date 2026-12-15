"""Small MongoDB repository with an in-memory fallback for local demos/tests."""
from datetime import datetime, timezone
from django.conf import settings

_memory = {"datasets": [], "models": [], "predictions": []}
_db = None

def db():
    global _db
    if _db is not None:
        return _db
    try:
        from pymongo import MongoClient
        client = MongoClient(settings.MONGO_URI, serverSelectionTimeoutMS=500)
        client.admin.command("ping")
        _db = client[settings.MONGO_DB_NAME]
    except Exception:
        _db = False
    return _db

def collection(name):
    return db()[name] if db() else None

def add(name, document):
    document = {**document, "created_at": datetime.now(timezone.utc).isoformat()}
    col = collection(name)
    if col:
        document["_id"] = str(col.insert_one(document).inserted_id)
    else:
        document["_id"] = str(len(_memory[name]) + 1)
        _memory[name].append(document)
    return document

def all_items(name):
    col = collection(name)
    if col:
        return [{**x, "_id": str(x["_id"])} for x in col.find().sort("created_at", -1)]
    return list(reversed(_memory[name]))
