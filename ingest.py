import pandas as pd
import sqlite3
import time
import os

# Configuration
CSV_FILE = 'train.csv'
DB_NAME = 'loan_data.db'
BATCH_SIZE = 50
DELAY_SECONDS = 2

def init_db():
    """Initializes the SQLite database and tables."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    # Create raw_loans table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS raw_loans (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        loan_id INTEGER,
        loan_amount REAL,
        funded_amount REAL,
        funded_amount_investor REAL,
        term INTEGER,
        batch_enrolled TEXT,
        interest_rate REAL,
        grade TEXT,
        sub_grade TEXT,
        employment_duration TEXT,
        home_ownership TEXT,
        verification_status TEXT,
        payment_plan TEXT,
        loan_title TEXT,
        debit_to_income REAL,
        delinquency_two_years INTEGER,
        inquires_six_months INTEGER,
        open_account INTEGER,
        public_record INTEGER,
        revolving_balance REAL,
        revolving_utilities REAL,
        total_accounts INTEGER,
        initial_list_status TEXT,
        total_received_interest REAL,
        total_received_late_fee REAL,
        recoveries REAL,
        collection_recovery_fee REAL,
        collection_12_months_medical INTEGER,
        application_type TEXT,
        last_week_pay INTEGER,
        accounts_delinquent INTEGER,
        total_collection_amount REAL,
        total_current_balance REAL,
        total_revolving_credit_limit REAL,
        loan_status INTEGER,
        ingestion_timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # Create processed_loans table for the next step
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS processed_loans (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        loan_id INTEGER,
        loan_amount REAL,
        interest_rate REAL,
        grade TEXT,
        debit_to_income REAL,
        home_ownership TEXT,
        verification_status TEXT,
        loan_status INTEGER,
        high_risk_flag INTEGER,
        risk_reason TEXT,
        processing_timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    conn.commit()
    conn.close()
    print("Database and tables initialized.")

def ingest_data():
    """Reads CSV in chunks and inserts into SQLite database to simulate continuous flow."""
    if not os.path.exists(CSV_FILE):
        print(f"Error: {CSV_FILE} not found. Please ensure it is in the same directory.")
        return

    print(f"Starting Data Ingestion from {CSV_FILE} in batches of {BATCH_SIZE}...")
    conn = sqlite3.connect(DB_NAME)
    
    try:
        # Read the CSV in chunks
        chunk_iter = pd.read_csv(CSV_FILE, chunksize=BATCH_SIZE)
        
        batch_num = 1
        for chunk in chunk_iter:
            # Map column names to standard DB column format (lowercase, underscores)
            chunk.columns = [
                'loan_id', 'loan_amount', 'funded_amount', 'funded_amount_investor', 'term', 
                'batch_enrolled', 'interest_rate', 'grade', 'sub_grade', 'employment_duration', 
                'home_ownership', 'verification_status', 'payment_plan', 'loan_title', 
                'debit_to_income', 'delinquency_two_years', 'inquires_six_months', 'open_account', 
                'public_record', 'revolving_balance', 'revolving_utilities', 'total_accounts', 
                'initial_list_status', 'total_received_interest', 'total_received_late_fee', 
                'recoveries', 'collection_recovery_fee', 'collection_12_months_medical', 
                'application_type', 'last_week_pay', 'accounts_delinquent', 'total_collection_amount', 
                'total_current_balance', 'total_revolving_credit_limit', 'loan_status'
            ]
            
            # Insert into database
            chunk.to_sql('raw_loans', conn, if_exists='append', index=False)
            print(f"Inserted batch {batch_num} ({len(chunk)} records). Waiting {DELAY_SECONDS}s...")
            
            batch_num += 1
            time.sleep(DELAY_SECONDS)
            
    except KeyboardInterrupt:
        print("\nIngestion stopped by user.")
    except Exception as e:
        print(f"An error occurred: {e}")
    finally:
        conn.close()
        print("Database connection closed.")

if __name__ == "__main__":
    init_db()
    ingest_data()
