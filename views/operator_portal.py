import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import streamlit as st
import pandas as pd
from datetime import datetime
from core.dynamic_pricing import calculate_milk_rate, calculate_payout
from core.anomaly_engine import detect_synthetic_milk_anomaly
from database.db import save_table

def render_operator_portal():
    user = st.session_state.current_user
    st.title(f"🏭 {user['center_name']} Operator Portal")
    st.caption(f"Center ID: `{user['center_id']}` | District: **{user['district']}**")
    
    tab1, tab2, tab3, tab4 = st.tabs(["🥛 Daily Operations", "🔔 Pending Approvals", "👥 Farmer Roster", "💰 P&L Financial Ledger"])
    
    # TAB 1: DAILY OPERATIONS
    with tab1:
        st.subheader("Log Daily Deposit")
        approved_farmers = st.session_state.farmers_db[
            (st.session_state.farmers_db['center_id'] == user['center_id']) & 
            (st.session_state.farmers_db['status'] == 'APPROVED')
        ]
        
        if approved_farmers.empty:
            st.warning("No approved farmers currently registered under this center.")
        else:
            c1, c2 = st.columns([1, 1.3])
            with c1:
                with st.form("op_deposit_form"):
                    f_options = {f"{r['farmer_id']} - {r['full_name']}": r['farmer_id'] for _, r in approved_farmers.iterrows()}
                    selected_label = st.selectbox("Select Approved Farmer", list(f_options.keys()))
                    fid = f_options[selected_label]
                    farmer_row = approved_farmers[approved_farmers['farmer_id'] == fid].iloc[0]
                    
                    shift = st.selectbox("Shift", ["Morning", "Evening"])
                    liters = st.number_input("Volume (Liters)", min_value=0.5, max_value=300.0, value=15.0)
                    fat = st.number_input("Fat %", min_value=1.0, max_value=12.0, value=4.2)
                    snf = st.number_input("SNF %", min_value=5.0, max_value=12.0, value=8.5)
                    
                    rate = calculate_milk_rate(fat, snf)
                    payout = calculate_payout(liters, rate)
                    st.info(f"Rate: **₹{rate}/L** | Payout: **₹{payout}**")
                    
                    if st.form_submit_button("Record Entry"):
                        anomaly = detect_synthetic_milk_anomaly(liters, fat, farmer_row['registered_cattle_count'])
                        txn_id = f"TXN{1000 + len(st.session_state.collections_db) + 1}"
                        new_col = {
                            "txn_id": txn_id,
                            "farmer_id": fid,
                            "center_id": user['center_id'],
                            "shift": shift,
                            "liters": liters,
                            "fat_percentage": fat,
                            "snf_percentage": snf,
                            "rate_per_liter": rate,
                            "total_payout": payout,
                            "status": anomaly['status'],
                            "collection_date": datetime.now().strftime("%Y-%m-%d"),
                            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M")
                        }
                        st.session_state.collections_db = pd.concat([pd.DataFrame([new_col]), st.session_state.collections_db], ignore_index=True)
                        save_table(st.session_state.collections_db, "collections.csv")
                        
                        if anomaly['flagged']:
                            st.warning(f"Recorded! ⚠️ Anomaly Flagged: {anomaly['reason']}")
                        else:
                            st.success(f"Deposit saved! Txn ID: `{txn_id}`")
                            
            with c2:
                st.subheader("Center Daily Ledger")
                center_cols = st.session_state.collections_db[st.session_state.collections_db['center_id'] == user['center_id']]
                st.dataframe(center_cols[['txn_id', 'farmer_id', 'shift', 'liters', 'total_payout', 'status']], use_container_width=True)

    # TAB 2: PENDING APPROVALS
    with tab2:
        st.subheader("Farmer Registration Queue")
        pending = st.session_state.farmers_db[
            (st.session_state.farmers_db['center_id'] == user['center_id']) & 
            (st.session_state.farmers_db['status'] == 'PENDING')
        ]
        
        if pending.empty:
            st.success("No pending approval requests.")
        else:
            for idx, p_farmer in pending.iterrows():
                with st.container():
                    col_info, col_btn1, col_btn2 = st.columns([3, 1, 1])
                    col_info.markdown(f"**{p_farmer['full_name']}** (`{p_farmer['farmer_id']}`) | Phone: {p_farmer['phone_number']} | Cattle: {p_farmer['registered_cattle_count']}")
                    
                    if col_btn1.button("✅ Approve", key=f"app_{p_farmer['farmer_id']}"):
                        f_idx = st.session_state.farmers_db[st.session_state.farmers_db['farmer_id'] == p_farmer['farmer_id']].index[0]
                        st.session_state.farmers_db.at[f_idx, 'status'] = 'APPROVED'
                        save_table(st.session_state.farmers_db, "farmers.csv")
                        st.rerun()
                        
                    if col_btn2.button("❌ Reject", key=f"rej_{p_farmer['farmer_id']}"):
                        f_idx = st.session_state.farmers_db[st.session_state.farmers_db['farmer_id'] == p_farmer['farmer_id']].index[0]
                        st.session_state.farmers_db.at[f_idx, 'status'] = 'REJECTED'
                        save_table(st.session_state.farmers_db, "farmers.csv")
                        st.rerun()
                    st.divider()

    # TAB 3: ROSTER MANAGEMENT
    with tab3:
        st.subheader("Active Farmer Roster")
        roster = st.session_state.farmers_db[st.session_state.farmers_db['center_id'] == user['center_id']]
        st.dataframe(roster[['farmer_id', 'full_name', 'phone_number', 'registered_cattle_count', 'status']], use_container_width=True)
        
        with st.expander("Deactivate / Remove Farmer"):
            rem_fid = st.selectbox("Select Farmer to Deactivate", roster['farmer_id'].tolist() if not roster.empty else [])
            if st.button("Deactivate Farmer"):
                if rem_fid:
                    f_idx = st.session_state.farmers_db[st.session_state.farmers_db['farmer_id'] == rem_fid].index[0]
                    st.session_state.farmers_db.at[f_idx, 'status'] = 'DEACTIVATED'
                    save_table(st.session_state.farmers_db, "farmers.csv")
                    st.success(f"Farmer {rem_fid} deactivated.")
                    st.rerun()

    # TAB 4: FINANCIAL P&L
    with tab4:
        st.subheader("Center Profit & Loss Accounting")
        c_cols = st.session_state.collections_db[st.session_state.collections_db['center_id'] == user['center_id']]
        c_exp = st.session_state.expenses_db[st.session_state.expenses_db['center_id'] == user['center_id']]
        
        gross_payouts = c_cols['total_payout'].sum() if not c_cols.empty else 0.0
        total_expenses = c_exp['amount'].sum() if not c_exp.empty else 0.0
        estimated_revenue = (c_cols['liters'].sum() if not c_cols.empty else 0.0) * 48.0
        net_profit = estimated_revenue - (gross_payouts + total_expenses)
        
        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Gross Revenue", f"₹{estimated_revenue:.2f}")
        k2.metric("Farmer Payouts", f"₹{gross_payouts:.2f}")
        k3.metric("Center Expenses", f"₹{total_expenses:.2f}")
        k4.metric("Net P&L", f"₹{net_profit:.2f}", delta=f"{net_profit:.2f}")
        
        st.markdown("---")
        with st.expander("➕ Add Center Expense"):
            e_cat = st.text_input("Expense Category", "Cold Storage Maintenance")
            e_amt = st.number_input("Amount (₹)", min_value=10.0, value=500.0)
            if st.button("Log Expense"):
                new_e = {
                    "expense_id": len(st.session_state.expenses_db) + 1,
                    "center_id": user['center_id'],
                    "category": e_cat,
                    "amount": e_amt,
                    "expense_date": datetime.now().strftime("%Y-%m-%d")
                }
                st.session_state.expenses_db = pd.concat([pd.DataFrame([new_e]), st.session_state.expenses_db], ignore_index=True)
                save_table(st.session_state.expenses_db, "expenses.csv")
                st.success("Expense logged.")
                st.rerun()
                
        st.dataframe(c_exp, use_container_width=True)