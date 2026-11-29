import psycopg
from psycopg.rows import dict_row
from config import get_db_url

def get_conn() -> psycopg.Connection:
    return psycopg.connect(get_db_url(), row_factory=dict_row)
