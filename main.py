from fastapi import FastAPI, UploadFile, HTTPException
from parser.kaspi import parse_kaspi_report

app = FastAPI()

@app.post("/reports/kaspi")
def upload_kaspi(file: UploadFile):
    if file.content_type != "application/pdf":
        raise HTTPException(415)
    txs = parse_kaspi_report(file.file)
    return len(txs)