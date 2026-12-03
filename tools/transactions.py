from models import Transaction
from db import get_conn

def save_txs(txs: list[Transaction]) -> int:
    with get_conn() as conn:
        inserted_count = 0
        query = "insert into transactions (account_id, tx_date, amount, currency, amount_kzt, kind, merchant_id, person_name, pair_id, raw_description, dedup_hash) values (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s) on conflict (dedup_hash) do nothing"
        for tx in txs:
            cur = conn.execute(query, (tx.account_id, tx.tx_date, tx.amount, tx.currency, tx.amount_kzt, tx.kind, tx.merchant_id, tx.person_name, tx.pair_id, tx.raw_description, tx.dedup_hash))
            inserted_count += cur.rowcount
    return inserted_count

def get_all_txs():
    with get_conn() as conn:
        query = "select id, account_id, tx_date, amount, currency, amount_kzt, kind, merchant_id, person_name, pair_id, raw_description, dedup_hash from transactions"
        return conn.execute(query).fetchall()