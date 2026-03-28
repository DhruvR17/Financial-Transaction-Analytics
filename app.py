import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px
import time

# Dashboard Configuration
st.set_page_config(page_title="Loan Analytics Dashboard", layout="wide")
DB_NAME = 'loan_data.db'

def fetch_data(query):
    try:
        conn = sqlite3.connect(DB_NAME)
        df = pd.read_sql(query, conn)
        conn.close()
        return df
    except sqlite3.OperationalError:
        return pd.DataFrame()

# Auto-refresh loop using Streamlit st.empty() placeholder
st.title("💸 Loan Analytics & Risk Monitoring System")
st.markdown("Monitor loan originations and automatically detect high-risk activity based on historical rules.")

# Sidebar Filters
st.sidebar.header("Filters")

# Fetch unique grades for filtering
grades_df = fetch_data("SELECT DISTINCT grade FROM processed_loans ORDER BY grade")
if not grades_df.empty and len(grades_df) > 0:
    selected_grade = st.sidebar.multiselect("Select Grade", options=grades_df['grade'].tolist(), default=grades_df['grade'].tolist()[:3] if len(grades_df) > 3 else grades_df['grade'].tolist())
else:
    selected_grade = []

st.sidebar.markdown("---")
st.sidebar.info("Dashboard auto-refreshes every 10 seconds to show simulated live ingestion.")

placeholder = st.empty()

while True:
    with placeholder.container():
        # Fetch Real-time Metrics
        total_loans_df = fetch_data("SELECT COUNT(*) as count, SUM(loan_amount) as total_amount FROM processed_loans")
        high_risk_df = fetch_data("SELECT COUNT(*) as count FROM processed_loans WHERE high_risk_flag = 1")
        
        if total_loans_df.empty or total_loans_df['count'][0] == 0:
            st.warning("Database is empty or currently initializing. Waiting for data ingestion...")
            time.sleep(10)
            continue
        
        total_count = total_loans_df['count'][0]
        total_amount = total_loans_df['total_amount'][0]
        total_risk = high_risk_df['count'][0] if not high_risk_df.empty else 0
        risk_pct = (total_risk / total_count * 100) if total_count > 0 else 0

        # KPI CARDS
        col1, col2, col3 = st.columns(3)
        col1.metric("Total Loans Processed", f"{total_count:,}")
        col2.metric("Total Loan Volume ($)", f"${total_amount:,.2f}")
        col3.metric("High Risk Loans Identified", f"{total_risk:,} ({risk_pct:.1f}%)", delta_color="inverse")
        
        st.markdown("---")
        
        # Build Grade query filter
        grade_filter = ""
        if selected_grade:
            grades_formatted = "','".join(selected_grade)
            grade_filter = f"WHERE grade IN ('{grades_formatted}')"
            
        # CHARTS
        col_chart1, col_chart2 = st.columns(2)
        
        with col_chart1:
            st.subheader("Distribution by Grade")
            grade_dist = fetch_data(f"SELECT grade, COUNT(*) as count, SUM(loan_amount) as volume FROM processed_loans {grade_filter} GROUP BY grade")
            if not grade_dist.empty:
                fig1 = px.bar(grade_dist, x='grade', y='volume', title="Total Volume by Loan Grade", color='grade', text_auto='.2s')
                st.plotly_chart(fig1, use_container_width=True)
            
        with col_chart2:
            st.subheader("Reason for High Risk Flags")
            risk_reason = fetch_data("SELECT risk_reason, COUNT(*) as count FROM processed_loans WHERE high_risk_flag = 1 GROUP BY risk_reason")
            if not risk_reason.empty:
                fig2 = px.pie(risk_reason, values='count', names='risk_reason', title="Breakdown of Flagged Loans", hole=0.4)
                st.plotly_chart(fig2, use_container_width=True)
                
        # DATA TABLE - recent high risk loans
        st.markdown("---")
        st.subheader("🚨 Recent High Risk Loans Flagged")
        recent_risk = fetch_data("SELECT id, loan_id, loan_amount, grade, interest_rate, debit_to_income, risk_reason, processing_timestamp FROM processed_loans WHERE high_risk_flag = 1 ORDER BY processing_timestamp DESC LIMIT 10")
        
        if not recent_risk.empty:
            st.dataframe(recent_risk, use_container_width=True)
        else:
            st.success("No high risk loans flagged recently!")
            
    time.sleep(10)
