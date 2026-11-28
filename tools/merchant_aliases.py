from models import ToolError
from db import get_conn

def get_merchant_aliases() -> list:
    with get_conn() as conn:
        query = "select raw_name, merchant_id from merchant_aliases"
        rows = conn.execute(query).fetchall()
        return rows

def get_merchant_aliases_by_name(raw_name: str) -> dict:
    with get_conn() as conn:
        query = "select raw_name, merchant_id from merchant_aliases where raw_name=%s"
        row = conn.execute(query,(raw_name,)).fetchone()
        if row is None:
            raise ToolError(f"Merchant with raw_name={raw_name} is not found")
        return row

def create_merchant_aliase(raw_name: str, merchant_id: int) -> str:
    with get_conn() as conn:
        query = "select name from merchants where id=%s"
        row = conn.execute(query, (merchant_id,)).fetchone()
        if row is None:
            raise ToolError(f"Merchant with merchant_id={merchant_id} is not found")
        query = "insert into merchant_aliases (raw_name, merchant_id) values (%s, %s)"
        return conn.execute(query, (raw_name, merchant_id)).statusmessage