from db import get_conn

def get_categories() -> list:
    with get_conn() as conn:
        query = "select id, code, name from categories"
        rows = conn.execute(query).fetchall()
        return rows