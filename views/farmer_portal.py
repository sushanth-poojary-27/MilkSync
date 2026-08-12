import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime, timedelta
from database.db import save_table

def render_farmer_portal():
    user = st.session_state.current_user
    st.title(f"🧑‍🌾 Welcome, {user['full_name']}")
    st.caption(f"Farmer ID: `{user['farmer_id']}` | District: **{user['district']}** | Status: **{user['status']}**")
    
    if user['status'] == 'PENDING':
        st.warning("⏳ **Account Pending Approval:** Your registration is currently awaiting verification by your local Collection Center Operator.")
        return
    elif user['status'] in ['REJECTED', 'DEACTIVATED']:
        st.error(f"❌ **Account Inactive:** Your account status is '{user['status']}'. Please contact your center operator.")
        return

    tab1, tab2, tab3 = st.tabs(["📖 Passbook & Receipts", "📊 Revenue & Yield Analytics", "👤 Profile & Herd Management"])
    
    df_col = st.session_state.collections_db
    user_col = df_col[df_col['farmer_id'] == user['farmer_id']].copy()
    
    with tab1:
        st.subheader("Digital Passbook Ledger")
        if not user_col.empty:
            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Registered Herd", f"{user['registered_cattle_count']} Cows")
            m2.metric("Total Milk Supplied", f"{user_col['liters'].sum():.1f} L")
            m3.metric("Total Earnings", f"₹{user_col['total_payout'].sum():.2f}")
            m4.metric("Avg Fat %", f"{user_col['fat_percentage'].mean():.1f}%")
            
            st.markdown("---")
            csv = user_col.to_csv(index=False).encode('utf-8')
            st.download_button("📥 Download Receipt Statement (CSV)", csv, f"Passbook_{user['farmer_id']}.csv", "text/csv")
            
            for _, row in user_col.sort_values(by='timestamp', ascending=False).iterrows():
                st.markdown(f"""
                **Txn ID:** `{row['txn_id']}` | **Date:** {row['timestamp']} | **Shift:** {row['shift']}  
                **Volume:** {row['liters']} L | **Fat:** {row['fat_percentage']}% | **SNF:** {row['snf_percentage']}% | **Rate:** ₹{row['rate_per_liter']}/L  
                ### **Net Payout: ₹{row['total_payout']:.2f}**
                ---
                """)
        else:
            st.info("No deposit records found for your account yet.")
            
    with tab2:
        st.subheader("Historical Supply Analytics")
        time_range = st.radio("Select View Period", ["Last 3 Months", "Last 6 Months"], horizontal=True)
        days = 90 if time_range == "Last 3 Months" else 180
        
        if not user_col.empty:
            user_col['date_obj'] = pd.to_datetime(user_col['timestamp'])
            cutoff = datetime.now() - timedelta(days=days)
            filtered_df = user_col[user_col['date_obj'] >= cutoff]
            
            fig = px.bar(filtered_df, x='collection_date', y='total_payout', color='shift', title=f"Earnings Trend ({time_range})", labels={'total_payout': 'Earnings (₹)', 'collection_date': 'Date'})
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Insufficient analytical history available.")

    with tab3:
        st.subheader("Manage Profile & Herd Info")
        with st.form("profile_form"):
            new_phone = st.text_input("Contact Number", value=str(user['phone_number']))
            new_address = st.text_area("Delivery / Farm Address", value=str(user['address']))
            new_cattle = st.number_input("Registered Cattle Count", min_value=1, value=int(user['registered_cattle_count']))
            
            if st.form_submit_button("Update Profile Details"):
                idx = st.session_state.farmers_db[st.session_state.farmers_db['farmer_id'] == user['farmer_id']].index[0]
                st.session_state.farmers_db.at[idx, 'phone_number'] = new_phone
                st.session_state.farmers_db.at[idx, 'address'] = new_address
                st.session_state.farmers_db.at[idx, 'registered_cattle_count'] = new_cattle
                st.session_state.current_user['registered_cattle_count'] = new_cattle
                
                save_table(st.session_state.farmers_db, "farmers.csv")
                st.success("Profile updated successfully!")