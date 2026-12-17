"""Load the breed reference data (catBreeds.json, dogBreeds.json) into MongoDB.

Usage:  python seed_mongo.py [mongo-uri] [database-name]
Defaults: mongodb://127.0.0.1:27017  stray2stay
"""
import json, os, sys
from pymongo import MongoClient

uri = sys.argv[1] if len(sys.argv) > 1 else "mongodb://127.0.0.1:27017"
db_name = sys.argv[2] if len(sys.argv) > 2 else "stray2stay"
here = os.path.dirname(os.path.abspath(__file__))

db = MongoClient(uri, serverSelectionTimeoutMS=8000)[db_name]
for name in ("catBreeds", "dogBreeds"):
    with open(os.path.join(here, f"{name}.json"), encoding="utf-8") as f:
        docs = json.load(f)
    db[name].delete_many({})
    if docs:
        db[name].insert_many(docs)
    print(f"{name}: {db[name].count_documents({})} documents in {db_name}")
