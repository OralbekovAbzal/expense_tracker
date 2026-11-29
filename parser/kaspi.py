import pdfplumber
from datetime import datetime
from models import kaspi_tx
import sys

def parse_row(row: list) -> tuple:
    row[1], _ = row[1].split("₸")
    row[1] = row[1].replace(" ", "")
    row[1] = row[1].replace(",", ".")
    row[1] = float(row[1])
    data = (datetime.strptime(row[0], "%d.%m.%y").date(), row[1], row[2], row[3])
    return data

def parse_kaspi_report(source):
    with pdfplumber.open(source) as file:
        start = False
        kaspi_txs = []
        for page in file.pages:
            table = page.extract_tables()
            if start and table:
                for row in table[0]:
                    try:
                        kaspi_txs.append(kaspi_tx(*parse_row(row)))
                    except ValueError as e:
                        sys.stderr.write(f"Error parsing Kaspi statement on line: {row}. Error: {e}\n")
            if not start and len(table) == 4:
                for row in table[3][1:]:
                    try:
                        kaspi_txs.append(kaspi_tx(*parse_row(row)))
                    except ValueError as e:
                        sys.stderr.write(f"Error parsing Kaspi statement on line: {row}. Error: {e}\n")
                start = True
        return kaspi_txs