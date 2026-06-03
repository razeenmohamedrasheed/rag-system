from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.database.session import get_db
from app.api.v1.authentication.router import router as authentication_router
from app.api.v1.registration.router import router as registration_router
from app.api.v1.documents.router import router as documents_router
import app.models

app = FastAPI()

@app.get("/health")
def health_check(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
        return {"status": "ok", "db": "connected"}
    except Exception as e:
        return {"status": "error", "db": str(e)}
    

app.include_router(registration_router)
app.include_router(authentication_router)
app.include_router(documents_router)