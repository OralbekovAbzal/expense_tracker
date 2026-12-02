from models import Transaction
from collections import Counter
from parser.kaspi import parse_kaspi_report, create_tx_from_kaspi
from tools.transactions import save_txs

def add_hash(txs: list[Transaction]) -> list[Transaction]:
    count = Counter()
    for tx in txs:
        date = tx.tx_date.isoformat().replace("-","")
        base = f"{date}-{tx.account_id}-{tx.amount:.2f}-{tx.raw_description}"
        tx.dedup_hash = f"{base}-{count[base]}"
        count[base] += 1
    return txs

def import_kaspi(source) -> dict:
    kaspi_txs = parse_kaspi_report(source)
    txs = [create_tx_from_kaspi(kaspi_tx) for kaspi_tx in kaspi_txs]
    hashed_txs = add_hash(txs)
    inserted_count = save_txs(hashed_txs)
    data = {
        "total": len(hashed_txs),
        "inserted": inserted_count,
        "skipped": len(hashed_txs) - inserted_count
    }
    return data