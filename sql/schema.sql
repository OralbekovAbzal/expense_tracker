CREATE TABLE categories (
    id    SERIAL PRIMARY KEY,
    code  TEXT UNIQUE NOT NULL,
    name  TEXT NOT NULL
);

CREATE TABLE merchants (
    id           SERIAL PRIMARY KEY,
    name         TEXT NOT NULL,
    category_id  INT NOT NULL REFERENCES categories(id)
);

CREATE TABLE merchant_aliases (
    raw_name     TEXT PRIMARY KEY,
    merchant_id  INT NOT NULL REFERENCES merchants(id)
);

CREATE TABLE accounts (
    id        SERIAL PRIMARY KEY,
    bank      TEXT NOT NULL,
    name      TEXT NOT NULL,
    iban      TEXT UNIQUE NOT NULL,
    currency  CHAR(3) NOT NULL,
    card_last4 CHAR(5)
);

CREATE TYPE tx_kind AS ENUM (
    'purchase', 'refund', 'transfer_out', 'transfer_in', 'internal', 'cash_withdrawal', 'cash_deposit'
);

CREATE TABLE transactions (
    id               BIGSERIAL PRIMARY KEY,
    account_id       INT NOT NULL REFERENCES accounts(id),
    tx_date          DATE NOT NULL,
    amount           NUMERIC(14,2) NOT NULL,
    currency         CHAR(3) NOT NULL DEFAULT 'KZT',
    amount_kzt       NUMERIC(14,2) NOT NULL,
    kind             tx_kind NOT NULL,
    merchant_id      INT REFERENCES merchants(id),
    person_name      TEXT,
    pair_id          BIGINT REFERENCES transactions(id),
    raw_description  TEXT NOT NULL,
    dedup_hash       TEXT UNIQUE NOT NULL
);