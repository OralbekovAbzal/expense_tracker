from fastapi import FastAPI, UploadFile, HTTPException
from services.import_statement import import_kaspi
from tools.transactions import get_all_txs

app = FastAPI()

@app.post("/reports/kaspi")
def upload_kaspi(file: UploadFile):
    if file.content_type != "application/pdf":
        raise HTTPException(415, "Only PDF files are supported")
    return import_kaspi(file.file)

@app.get("/transactions")
def get_all_transactions():
    return get_all_txs()