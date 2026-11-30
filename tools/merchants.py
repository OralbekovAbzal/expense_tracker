from models import ToolError
from db import get_conn

def get_merchants() -> list:
    with get_conn() as conn:
        query = "select id, name, category_id from merchants"
        rows = conn.execute(query).fetchall()
        data = []
        for row in rows:
            data.append({
                "id": row["id"],
                "name": row["name"],
                "category_id": row["category_id"]
            })
        return data

def get_merchant_by_id(m_id: int) -> dict:
    with get_conn() as conn:
        query = "select name, category_id from merchants where id=%s"
        row = conn.execute(query,(m_id,)).fetchone()
        if row is None:
            raise ToolError(f"Merchant with id={m_id} is not found")
        return row

def create_merchant(name: str, category_id: int | None = None) -> int:
    with get_conn() as conn:
        query = "select name from categories where id=%s"
        row = conn.execute(query, (category_id,)).fetchone()
        if row is None:
            raise ToolError(f"Category with category_id={category_id} is not found")
        
        query = "insert into merchants (name, category_id) values (%s, %s) returning id"
        row = conn.execute(query, (name, category_id)).fetchone()
        return row["id"]
