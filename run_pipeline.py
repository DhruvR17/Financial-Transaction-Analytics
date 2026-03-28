import time
import subprocess
import sys
import threading
import os

print("======================================================")
print("   Starting Loan Analytics & Monitoring Pipeline      ")
print("======================================================")

# Ensure the database exists or create it using ingest.py
if not os.path.exists("loan_data.db"):
    print("[Pipeline] Note: loan_data.db not found. The ingestion script will create it automatically.")
    
def run_ingestion():
    print("[Ingestion Wrapper] Starting ingestion script (ingest.py)...")
    subprocess.Popen([sys.executable, "ingest.py"])
    
def run_processing():
    print("[Processing Wrapper] Starting processing script (process.py)...")
    subprocess.Popen([sys.executable, "process.py"])

def run_dashboard():
    print("[Dashboard Wrapper] Starting Streamlit Dashboard (app.py) on port 8501...")
    subprocess.Popen([sys.executable, "-m", "streamlit", "run", "app.py"])

try:
    # Set up threads/processes
    t1 = threading.Thread(target=run_ingestion)
    t2 = threading.Thread(target=run_processing)
    t3 = threading.Thread(target=run_dashboard)
    
    t1.start()
    time.sleep(2) # Stagger startups
    t2.start()
    time.sleep(2)
    t3.start()
    
    print("\n[Pipeline] All services are running! Press Ctrl+C to terminate everything.")
    
    # Keep main thread alive
    while True:
        time.sleep(1)
        
except KeyboardInterrupt:
    print("\n[Pipeline] Terminating all pipeline services...")
    # NOTE: since we used Popen, the subprocesses may stay alive in Windows.
    # A cleaner approach for production is using a process pool or proper daemonization.
    print("[Pipeline] Please close the terminal to ensure child processes stop.")
    sys.exit(0)
