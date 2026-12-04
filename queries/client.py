"""
Create a PyMongo client from the environment.
"""

import os
import urllib.parse

from dotenv import load_dotenv
from pymongo import MongoClient


def init_client():
    load_dotenv()
    host = os.environ.get("MONGO_HOST", "").strip() or "localhost"

    db_user = os.environ["DB_USER"]
    db_password = os.environ["DB_PASSWORD"]
    safe_user = urllib.parse.quote_plus(db_user)
    safe_password = urllib.parse.quote_plus(db_password)
    uri = f"mongodb://{safe_user}:{safe_password}@{host}:27017/?authSource=admin"
    return MongoClient(uri, serverSelectionTimeoutMS=5000)
