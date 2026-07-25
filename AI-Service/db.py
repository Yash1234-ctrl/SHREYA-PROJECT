import os
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv(Path(__file__).resolve().parent / '.env')

MONGO_URI = os.getenv('MONGO_URI') or 'mongodb+srv://yashinamdar71_db_user:oO82avefL1TfJ21x@cluster0.mbbm6fu.mongodb.net/?appName=Cluster0'
DB_NAME = os.getenv('MONGO_DB_NAME', 'AIService')

client = MongoClient(MONGO_URI)
db = client[DB_NAME]


def save_analysis(record_type: str, request_data: dict, response_data: dict):
    doc = {
        'type': record_type,
        'request': request_data,
        'response': response_data,
        'created_at': datetime.utcnow(),
    }
    try:
        result = db.Analysis.insert_one(doc)
        return str(result.inserted_id)
    except Exception as exc:
        print(f'Warning: could not save analysis record: {exc}')
        return None
