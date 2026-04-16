from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
import pandas as pd
from database import get_db
from reconciliation import perform_reconciliation

app = FastAPI(title="Transaction Reconciliation API")

# Allow CORS for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def fetch_reconciliation_data(db: Session):
    if db is None:
        raise HTTPException(status_code=500, detail="Database connection not configured. Check MySQL parameters.")
        
    try:
        # Fetch data using raw SQL queries via pandas
        platform_df = pd.read_sql("SELECT txn_id, amount, txn_date, type FROM platform_transactions", con=db.bind)
        bank_df = pd.read_sql("SELECT txn_id, amount, settlement_date FROM bank_settlements", con=db.bind)
        return perform_reconciliation(platform_df, bank_df)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
def health_check():
    return {"status": "ok", "message": "Reconciliation system backend is running"}

@app.get("/summary")
def get_summary(db: Session = Depends(get_db)):
    result = fetch_reconciliation_data(db)
    return result["summary"]

@app.get("/exceptions")
def get_exceptions(db: Session = Depends(get_db)):
    result = fetch_reconciliation_data(db)
    return result["exceptions"]

@app.get("/reconcile")
def run_reconciliation(db: Session = Depends(get_db)):
    return fetch_reconciliation_data(db)
