from pymongo import MongoClient
import os
from dotenv import load_dotenv

load_dotenv(override=True)

def get_db_connection():
    uri = os.getenv("MONGODB_URI")

    client = MongoClient(uri)

    # IMPORTANT: specify DB name explicitly
    db = client["rads_db"]

    return db


def init_database():
    db = get_db_connection()

    db.operators.create_index("username", unique=True)
    db.detection_logs.create_index("operator_id")
    db.alert_logs.create_index("operator_id")

    print("MongoDB Atlas connected successfully")