import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime

# Import Core Algorithmic Engines
from core.dynamic_pricing import calculate_milk_rate, calculate_payout
from core.anomaly_engine import detect_synthetic_milk_anomaly

# Page Layout Configuration
st.set_page_config(page_title="MilkSync Platform", page_icon="🥛", layout="wide")

st.markdown("""
    <style>
    .main { background-color: #f8f9fa; }
    .stMetric { background-color: #ffffff; padding: 10px; border-radius: 8px; box-shadow: 0 1px 3px rgba(0,0,0,0.1); }
    </style>
""", unsafe_allow_html=True)

# Initialize Session State Data (In-Memory Database for Demo Resilience)
if 'collections' not in st.session_state:
    st.session_state.collections = pd.DataFrame([
        {"Txn_ID": "TXN1001", "Farmer_ID": "FARM-101", "Farmer_Name": "Ramesh Patil", "Shift": "Morning", "Liters": 18.5, "Fat": 4.2, "SNF": 8.5, "Rate_Per_L": 42.50, "Total_Payout": 786.25, "Cattle_Count": 3, "Status": "Normal", "Timestamp": "2026-08-12 06:30"},
        {"Txn_ID": "TXN1002", "Farmer_ID": "FARM-102", "Farmer_Name": "Suresh Kumar", "Shift": "Morning", "Liters": 85.0, "Fat": 2.1, "SNF": 6.8, "Rate_Per_L": 30.00, "Total_Payout": 2550.00, "Cattle_Count": 2, "Status": "⚠️ High Risk (Anomaly)", "Timestamp": "2026-08-12 07:15"},
        {"Txn_ID": "TXN1003", "Farmer_ID": "FARM-103", "Farmer_Name": "Ganesh Shinde", "Shift": "Morning", "Liters": 22.0, "Fat": 4.5, "SNF": 8.7, "Rate_Per_L": 45.00, "Total_Payout": 990.00, "Cattle_Count": 4, "Status": "Normal", "Timestamp": "2026-08-12 07:45"}
    ])

if 'expenses' not in st.session_state:
    st.session_state.expenses = pd.DataFrame([
        {"Expense_ID": 1, "Category": "Transport & Chilling Logistics", "Amount": 4500.0, "Date": "2026-08-10"},
        {"Expense_ID": 2, "Category": "Chemical Reagents & Lactometers", "Amount": 1200.0, "Date": "2026-08-11"}
    ])

# Header Title
st.title("🥛 MilkSync Supply Chain Platform")
st.caption("Digital Milk Collection Ledger, Dynamic Payout Engine & Quality Anomaly Detection Pipeline")
st.markdown("---")

# Navigation Sidebar
portal = st.sidebar.radio("Select Portal Interface", ["🏭 Collection Center Operator", "🧑‍🌾 Farmer Self-Service", "🏛️ Govt & Regional Analytics"])

# -----------------------------------------------------------------------------
# PORTAL 1: COLLECTION CENTER OPERATOR
# -----------------------------------------------------------------------------
if portal == "🏭 Collection Center Operator":
    st.header("Daily Milk Deposit & Expense Management")
    
    col1, col2 = st.columns([1, 1.4])
    
    with col1:
        st.subheader("Record New Deposit")
        with st.form("deposit_form"):
            farmer_choice = st.selectbox("Select Registered Farmer", [
                "FARM-101 | Ramesh Patil (3 Cows)", 
                "FARM-102 | Suresh Kumar (2 Cows)", 
                "FARM-103 | Ganesh Shinde (4 Cows)"
            ])
            
            shift = st.selectbox("Collection Shift", ["Morning", "Evening"])
            liters = st.number_input("Volume (Liters)", min_value=0.5, max_value=200.0, value=15.0, step=0.5)
            fat = st.number_input("Fat Percentage (%)", min_value=1.0, max_value=10.0, value=4.2, step=0.1)
            snf = st.number_input("SNF Percentage (%)", min_value=5.0, max_value=12.0, value=8.5, step=0.1)
            
            # Dynamic Calculation via Core Engine
            rate = calculate_milk_rate(fat, snf)
            payout = calculate_payout(liters, rate)
            
            st.info(f"**Calculated Dynamic Rate:** ₹{rate}/L\n\n**Net Payout:** ₹{payout}")
            
            submitted = st.form_submit_button("Submit Deposit Record")
            
            if submitted:
                parts = farmer_choice.split(" | ")
                f_id = parts[0]
                f_name = parts[1].split(" (")[0]
                cattle_cnt = int(parts[1].split("(")[1].replace(" Cows)", ""))
                
                # Anomaly Detection Pipeline Execution
                anomaly_check = detect_synthetic_milk_anomaly(liters, fat, cattle_cnt)
                
                new_txn = {
                    "Txn_ID": f"TXN{1000 + len(st.session_state.collections) + 1}",
                    "Farmer_ID": f_id,
                    "Farmer_Name": f_name,
                    "Shift": shift,
                    "Liters": liters,
                    "Fat": fat,
                    "SNF": snf,
                    "Rate_Per_L": rate,
                    "Total_Payout": payout,
                    "Cattle_Count": cattle_cnt,
                    "Status": anomaly_check["status"],
                    "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M")
                }
                
                st.session_state.collections = pd.concat([pd.DataFrame([new_txn]), st.session_state.collections], ignore_index=True)
                
                if anomaly_check["flagged"]:
                    st.warning(f"Record Saved! ⚠️ Anomaly Flagged: {anomaly_check['reason']}")
                else:
                    st.success(f"Deposit Recorded Successfully! Transaction ID: {new_txn['Txn_ID']}")

    with col2:
        st.subheader("Center Collection Ledger")
        st.dataframe(st.session_state.collections[["Txn_ID", "Farmer_Name", "Shift", "Liters", "Fat", "Total_Payout", "Status"]], use_container_width=True)
        
        st.markdown("---")
        st.subheader("Operational Expense Accounting")
        with st.expander("➕ Log Center Expense"):
            exp_cat = st.text_input("Expense Category", "Cold Storage Maintenance")
            exp_amt = st.number_input("Amount (₹)", min_value=50.0, value=1500.0, step=100.0)
            if st.button("Save Expense"):
                new_exp = {
                    "Expense_ID": len(st.session_state.expenses) + 1,
                    "Category": exp_cat,
                    "Amount": exp_amt,
                    "Date": datetime.now().strftime("%Y-%m-%d")
                }
                st.session_state.expenses = pd.concat([pd.DataFrame([new_exp]), st.session_state.expenses], ignore_index=True)
                st.success("Expense logged to financial ledger.")
                
        st.dataframe(st.session_state.expenses, use_container_width=True)

# -----------------------------------------------------------------------------
# PORTAL 2: FARMER SELF-SERVICE
# -----------------------------------------------------------------------------
elif portal == "🧑‍🌾 Farmer Self-Service":
    st.header("Farmer Passbook & Digital Receipts")
    
    farmer_id_select = st.selectbox("Select Farmer Account", ["FARM-101 (Ramesh Patil)", "FARM-102 (Suresh Kumar)", "FARM-103 (Ganesh Shinde)"])
    selected_fid = farmer_id_select.split()[0]
    
    f_records = st.session_state.collections[st.session_state.collections["Farmer_ID"] == selected_fid]
    
    if not f_records.empty:
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Registered Herd Size", f"{f_records['Cattle_Count'].iloc[0]} Cows")
        m2.metric("Total Milk Supplied", f"{f_records['Liters'].sum():.1f} L")
        m3.metric("Total Payout Earned", f"₹{f_records['Total_Payout'].sum():.2f}")
        m4.metric("Avg Fat Content", f"{f_records['Fat'].mean():.1f}%")
        
        st.markdown("---")
        st.subheader("Digital Deposit Slips")
        for idx, row in f_records.iterrows():
            st.markdown(f"""
            **Transaction Reference:** `{row['Txn_ID']}` | **Date:** {row['Timestamp']} | **Shift:** {row['Shift']}  
            **Quantity:** {row['Liters']} L | **Quality metrics:** {row['Fat']}% Fat, {row['SNF']}% SNF  
            **Applied Rate:** ₹{row['Rate_Per_L']}/L  
            #### **Net Earnings: ₹{row['Total_Payout']:.2f}**
            ---
            """)

# -----------------------------------------------------------------------------
# PORTAL 3: GOVT & REGIONAL ANALYTICS
# -----------------------------------------------------------------------------
elif portal == "🏛️ Govt & Regional Analytics":
    st.header("Regional Census & Synthetic Milk Audit Dashboard")
    
    tot_vol = st.session_state.collections["Liters"].sum()
    tot_herd = st.session_state.collections["Cattle_Count"].unique().sum()
    anomalies_cnt = len(st.session_state.collections[st.session_state.collections["Status"].str.contains("Anomaly")])
    
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Volume Collected", f"{tot_vol:.1f} L")
    c2.metric("Registered Cattle Census", f"{tot_herd} Cattle")
    c3.metric("Avg Productivity", f"{(tot_vol / max(tot_herd, 1)):.1f} L/cow")
    c4.metric("Quality Anomalies Flagged", f"{anomalies_cnt} Records")
    
    st.markdown("---")
    
    left_col, right_col = st.columns([1.2, 1])
    
    with left_col:
        st.subheader("⚠️ Synthetic Milk & Fraud Audit Queue")
        flagged_df = st.session_state.collections[st.session_state.collections["Status"].str.contains("Anomaly")]
        if not flagged_df.empty:
            st.error("Automated Anomaly Engine Flagged the Following High-Risk Entries:")
            st.dataframe(flagged_df[["Txn_ID", "Farmer_Name", "Liters", "Cattle_Count", "Fat", "Status"]], use_container_width=True)
        else:
            st.success("All current collection entries fall within biological threshold limits.")
            
    with right_col:
        st.subheader("Collection Breakdown by Shift")
        shift_fig = px.pie(st.session_state.collections, names='Shift', values='Liters', title="Volume Share (Morning vs Evening)")
        st.plotly_chart(shift_fig, use_container_width=True)