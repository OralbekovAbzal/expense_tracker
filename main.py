from fastapi import FastAPI, UploadFile, HTTPException
from services.import_statement import import_kaspi

app = FastAPI()

@app.post("/reports/kaspi")
def upload_kaspi(file: UploadFile):
    if file.content_type != "application/pdf":
        raise HTTPException(415, "Only PDF files are supported")
    return import_kaspi(file.file)