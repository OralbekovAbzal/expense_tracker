import os
import psycopg
from psycopg.rows import dict_row
from dotenv import load_dotenv

load_dotenv()

def get_conn() -> psycopg.Connection:
    return psycopg.connect(os.getenv("DATABASE_URL"), row_factory=dict_row)
