import pandas as pd
import sqlite3
import time

DB_NAME = 'loan_data.db'
BATCH_SIZE = 50
DELAY_SECONDS = 5

def process_data():
    """Reads unarchived raw data, processes it, flags risks, and saves to processed_loans."""
    print("Starting Processing Service...")
    while True:
        try:
            conn = sqlite3.connect(DB_NAME)
            # Find the max ID we have already processed
            max_processed_df = pd.read_sql("SELECT MAX(id) as max_id FROM processed_loans", conn)
            max_processed_id = max_processed_df['max_id'][0]
            
            if pd.isna(max_processed_id):
                max_processed_id = 0
                
            # Fetch new records
            query = f"SELECT * FROM raw_loans WHERE id > {max_processed_id} LIMIT {BATCH_SIZE}"
            df = pd.read_sql(query, conn)
            
            if len(df) == 0:
                print(f"No new records to process. Waiting {DELAY_SECONDS}s...")
                time.sleep(DELAY_SECONDS)
                continue
                
            print(f"Processing {len(df)} new loan records...")
            
            # Data Cleaning & Feature Engineering
            df['loan_amount'] = pd.to_numeric(df['loan_amount'], errors='coerce').fillna(0)
            df['interest_rate'] = pd.to_numeric(df['interest_rate'], errors='coerce').fillna(0)
            df['debit_to_income'] = pd.to_numeric(df['debit_to_income'], errors='coerce').fillna(0)
            df['grade'] = df['grade'].fillna('Unknown')
            
            # Risk Scoring Logic
            # Flag 1: High Loan Amount (> 25000) combined with Poor Grade (E, F, G)
            high_amount_poor_grade = (df['loan_amount'] > 25000) & (df['grade'].isin(['E', 'F', 'G']))
            
            # Flag 2: Extreme DTI (> 35) + High Interest Rate (> 15%)
            extreme_dti_rate = (df['debit_to_income'] > 35) & (df['interest_rate'] > 15)
            
            df['high_risk_flag'] = (high_amount_poor_grade | extreme_dti_rate).astype(int)
            
            # Risk Reason
            df['risk_reason'] = "None"
            df.loc[high_amount_poor_grade, 'risk_reason'] = "High Amount + Poor Grade"
            df.loc[extreme_dti_rate, 'risk_reason'] = "Extreme DTI + High Rate"
            df.loc[high_amount_poor_grade & extreme_dti_rate, 'risk_reason'] = "Multiple Risk Factors"
            
            # Prepare processed DataFrame mapping to SQL columns
            processed_df = df[['id', 'loan_id', 'loan_amount', 'interest_rate', 'grade', 
                               'debit_to_income', 'home_ownership', 'verification_status', 
                               'loan_status', 'high_risk_flag', 'risk_reason']]
                               
            # Insert processed data
            processed_df.to_sql('processed_loans', conn, if_exists='append', index=False)
            
            print(f"Successfully processed and stored {len(processed_df)} records.")
            time.sleep(DELAY_SECONDS)
            
        except Exception as e:
            print(f"Error during processing: {e}")
            time.sleep(DELAY_SECONDS)
        finally:
            conn.close()

if __name__ == "__main__":
    process_data()
