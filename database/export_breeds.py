"""One-time helper for maintainers: copy breed reference data from the team MongoDB
into catBreeds.json / dogBreeds.json next to this script.

Usage:  python export_breeds.py <path-to-a-backend-.env-that-points-at-the-team-MongoDB>
"""
import json, os, re, sys
from pymongo import MongoClient

env_path = sys.argv[1]
env = {}
for line in open(env_path, encoding="utf-8"):
    m = re.match(r"\s*([A-Z_]+)\s*=\s*(.*)$", line)
    if m:
        env[m.group(1)] = m.group(2).strip().strip('"').strip("'")

client = MongoClient(env["MONGO_DB_URI"], serverSelectionTimeoutMS=8000)
db = client[env["MONGO_DB_NAME"]]
here = os.path.dirname(os.path.abspath(__file__))
for name in ("catBreeds", "dogBreeds"):
    docs = list(db[name].find({}, {"_id": 0}))
    with open(os.path.join(here, f"{name}.json"), "w", encoding="utf-8") as f:
        json.dump(docs, f, ensure_ascii=False, indent=2, default=str)
    print(f"{name}: exported {len(docs)} documents")
