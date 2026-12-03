import datetime
from pydantic import BaseModel, Field
from typing import Literal
from dataclasses import dataclass

class ToolError(Exception):
    pass

TxKind = Literal['purchase', 'refund', 'transfer_out', 'transfer_in', 'internal', 'cash_withdrawal', 'cash_deposit']

class Transaction(BaseModel):
    account_id: int
    tx_date: datetime.date
    amount: float
    currency: str = Field(max_length=3,default="KZT")
    amount_kzt: float
    kind: TxKind
    merchant_id: int | None = None
    person_name: str | None = None
    pair_id: int | None = None
    raw_description: str
    dedup_hash: str

@dataclass
class kaspi_tx:
    date: datetime.date
    amount: float
    transaction: str
    details: str
    account_number: str
    card_last4: str