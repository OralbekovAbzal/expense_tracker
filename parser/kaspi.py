import pdfplumber
from datetime import datetime
from models import kaspi_tx, Transaction
import sys
from db import get_conn
from google import genai
from tools.merchants import get_merchants, create_merchant
from pydantic import BaseModel, Field
from typing import Annotated
import json
from tools.merchant_aliases import create_merchant_aliase
from config import get_gemini_api_key
from collections import Counter

MERCHANT_PROMPT = """
You are a merchant matching module in a personal expense tracking app.
The user is from Kazakhstan and uploads bank statements (Kaspi, Freedom).

You are given:
1. A merchant name from a bank statement — a raw string as written by the bank.
2. A list of known merchants in JSON format: id, name, category_id.

Task: determine whether the merchant from the statement is one of the known merchants.

Matching rules:
- The same merchant may be written differently in statements from different banks.
- Names may be in Russian Cyrillic, Kazakh Cyrillic, or Latin transliteration:
  "ИП ҚЫДЫРМАЕВ ДАРХАН БҰРХАНҰЛЫ" and "IP QYDYRMAEV DARHAN BU" are the same merchant.
- Ignore service parts: "ИП", "IP", "ТОО", "LLP", city and country suffixes
  ("ASTANA KZ", "ALMATY KZ"), payment system codes.
- Names may be truncated by the bank: "BU" is the beginning of the patronymic "БҰРХАНҰЛЫ".
- Case and punctuation do not matter.

Return null when:
- The merchant does not match any merchant in the list.
- You are not sure. Creating a new merchant is better than linking a purchase
  to the wrong one: a wrong match will corrupt categories of all future purchases.
- The list of merchants is empty.

Never invent an id that is not in the list.

Respond with JSON only, following the schema, without explanations.
Examples:
{"id": 5}
{"id": null}
""".strip()

class Merchant_decision(BaseModel):
    id: Annotated[int, Field(gt=0)] | None = None

def get_account_number(source) -> tuple:
    with pdfplumber.open(source) as file:
        for page in file.pages[1:2]:
            tables = page.extract_tables()
            card_number = tables[0][0][4]
            account_number = tables[0][1][4]
    return (card_number, account_number)

def parse_row(row: list, numbers: tuple) -> tuple:
    row[1], _ = row[1].split("₸")
    row[1] = row[1].replace(" ", "")
    row[1] = row[1].replace(",", ".")
    row[1] = float(row[1])
    data = (datetime.strptime(row[0], "%d.%m.%y").date(), row[1], row[2], row[3], numbers[1], numbers[0])
    return data

def parse_kaspi_report(source):
    numbers = get_account_number(source)
    with pdfplumber.open(source) as file:
        start = False
        kaspi_txs = []
        for page in file.pages:
            table = page.extract_tables()
            if start and table:
                for row in table[0]:
                    try:
                        kaspi_txs.append(kaspi_tx(*parse_row(row, numbers)))
                    except ValueError as e:
                        sys.stderr.write(f"Error parsing Kaspi statement on line: {row}. Error: {e}\n")
            if not start and len(table) == 4:
                for row in table[3][1:]:
                    try:
                        kaspi_txs.append(kaspi_tx(*parse_row(row, numbers)))
                    except ValueError as e:
                        sys.stderr.write(f"Error parsing Kaspi statement on line: {row}. Error: {e}\n")
                start = True
        return kaspi_txs

def get_or_create_account(iban: str, last4: str) -> int:
    with get_conn() as conn:
        query = "select id from accounts where iban = %s"
        row = conn.execute(query, (iban,)).fetchone()
        if row is None:
            query = "insert into accounts (bank, name, iban, currency, card_last4) values ('Kaspi', 'Kaspi Gold', %s, 'KZT', %s) returning id"
            row = conn.execute(query, (iban, last4)).fetchone()
        account_id = row["id"]
        return account_id

def kaspi_kind(transaction: str, details: str) -> tuple:
    person_name = None
    if details == "From card of other banks":
        kind = "transfer_in"
    elif transaction == "Replenishment" or transaction == "Transfers":
        kind = "transfer_in" if transaction == "Replenishment" else "transfer_out"
        person_name = details
    elif transaction == "Purchases":
        kind = "purchase"
    else:
        raise ValueError(f"Unknown Kaspi transaction type: {transaction}")
    return (kind, person_name)

def get_or_create_merchant(details: str) -> int:
    with get_conn() as conn:
        query = "select merchant_id from merchant_aliases where raw_name=%s"
        row = conn.execute(query, (details,)).fetchone()
        if row is None:
            input = (
                f"{MERCHANT_PROMPT}\n\n"
                f"Statement merchant name: {details}\n\n"
                f"Known merchants:\n{json.dumps(get_merchants(), ensure_ascii=False)}"
            )
            client = genai.Client(api_key=get_gemini_api_key())
            interaction = client.interactions.create(
                model="gemini-3.1-flash-lite",
                input=input,
                response_format={
                    "type": "text",
                    "mime_type": "application/json",
                    "schema": Merchant_decision.model_json_schema()
                }
            )
            merchant_id = Merchant_decision.model_validate_json(interaction.output_text).id
            if merchant_id is None:
                merchant_id = create_merchant(details, 14)
            create_merchant_aliase(details, merchant_id)
            return merchant_id
        return row["merchant_id"]

def create_tx_from_kaspi(kaspi_tx: kaspi_tx) -> Transaction:
    merchant_id = None
    pair_id = None
    raw_description = kaspi_tx.details

    account_id = get_or_create_account(kaspi_tx.account_number, kaspi_tx.card_last4)

    kind, person_name = kaspi_kind(kaspi_tx.transaction, kaspi_tx.details)  

    if kind == "purchase":
        merchant_id = get_or_create_merchant(kaspi_tx.details)

    tx = Transaction(account_id=account_id, tx_date=kaspi_tx.date, amount=kaspi_tx.amount, amount_kzt=kaspi_tx.amount, kind=kind, merchant_id=merchant_id, person_name=person_name, pair_id=pair_id, raw_description=raw_description, dedup_hash="")

    return tx

def add_hash(txs: list[Transaction]) -> list[Transaction]:
    count = Counter()
    for tx in txs:
        date = tx.tx_date.isoformat().replace("-","")
        base = f"{date}-{tx.account_id}-{tx.amount}-{tx.raw_description}"
        tx.dedup_hash = f"{base}-{count[base]}"
        count[base] += 1
    return txs