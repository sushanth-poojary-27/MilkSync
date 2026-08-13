import sys
import os
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

import streamlit as st
import pandas as pd
from datetime import datetime

from database.db import load_or_seed
from core.auth import authenticate_farmer, register_farmer, authenticate_operator
from views.farmer_portal import render_farmer_portal
from views.operator_portal import render_operator_portal
from views.govt_portal import render_govt_portal

st.set_page_config(page_title="MilkSync Supply Chain Platform", page_icon="🥛", layout="wide")

# Persistent File-Backed Seed Loads
SEED_FARMERS = [
    {"farmer_id": "FARM-101", "center_id": "CENTER-PUNE", "full_name": "Ramesh Patil", "phone_number": "9876543210", "password": "pass", "address": "Haveli, Pune", "district": "Pune", "registered_cattle_count": 3, "status": "APPROVED"},
    {"farmer_id": "FARM-102", "center_id": "CENTER-PUNE", "full_name": "Suresh Kumar", "phone_number": "9876543211", "password": "pass", "address": "Shirur, Pune", "district": "Pune", "registered_cattle_count": 2, "status": "APPROVED"},
    {"farmer_id": "FARM-103", "center_id": "CENTER-KOLHAPUR", "full_name": "Ganesh Shinde", "phone_number": "9876543212", "password": "pass", "address": "Karveer, Kolhapur", "district": "Kolhapur", "registered_cattle_count": 4, "status": "APPROVED"},
    {"farmer_id": "FARM-104", "center_id": "CENTER-PUNE", "full_name": "Anil Deshmukh", "phone_number": "9876543213", "password": "pass", "address": "Baramati, Pune", "district": "Pune", "registered_cattle_count": 2, "status": "PENDING"}
]

SEED_CENTERS = [
    {"center_id": "CENTER-PUNE", "center_name": "Pune Central Milk Hub", "district": "Pune", "operator_passcode": "admin123"},
    {"center_id": "CENTER-KOLHAPUR", "center_name": "Kolhapur Co-Op Union", "district": "Kolhapur", "operator_passcode": "admin123"},
    {"center_id": "CENTER-SANGLI", "center_name": "Sangli Dairy Federation", "district": "Sangli", "operator_passcode": "admin123"}
]

SEED_COLLECTIONS = [
    {"txn_id": "TXN1001", "farmer_id": "FARM-101", "center_id": "CENTER-PUNE", "shift": "Morning", "liters": 18.5, "fat_percentage": 4.2, "snf_percentage": 8.5, "rate_per_liter": 42.5, "total_payout": 786.25, "status": "Normal", "collection_date": "2026-08-12", "timestamp": "2026-08-12 06:30"},
    {"txn_id": "TXN1002", "farmer_id": "FARM-102", "center_id": "CENTER-PUNE", "shift": "Morning", "liters": 85.0, "fat_percentage": 2.1, "snf_percentage": 6.8, "rate_per_liter": 30.0, "total_payout": 2550.0, "status": "⚠️ High Risk (Anomaly)", "collection_date": "2026-08-12", "timestamp": "2026-08-12 07:15"},
    {"txn_id": "TXN1003", "farmer_id": "FARM-103", "center_id": "CENTER-KOLHAPUR", "shift": "Morning", "liters": 22.0, "fat_percentage": 4.5, "snf_percentage": 8.7, "rate_per_liter": 45.0, "total_payout": 990.0, "status": "Normal", "collection_date": "2026-08-12", "timestamp": "2026-08-12 07:45"}
]

SEED_EXPENSES = [
    {"expense_id": 1, "center_id": "CENTER-PUNE", "category": "Logistics & Chilling", "amount": 4500.0, "expense_date": "2026-08-10"},
    {"expense_id": 2, "center_id": "CENTER-KOLHAPUR", "category": "Testing Chemicals", "amount": 1200.0, "expense_date": "2026-08-11"}
]

# Load permanently saved data (or seed on first run)
if 'farmers_db' not in st.session_state:
    st.session_state.farmers_db = load_or_seed("farmers.csv", SEED_FARMERS)

if 'centers_db' not in st.session_state:
    st.session_state.centers_db = load_or_seed("centers.csv", SEED_CENTERS)

if 'collections_db' not in st.session_state:
    st.session_state.collections_db = load_or_seed("collections.csv", SEED_COLLECTIONS)

if 'expenses_db' not in st.session_state:
    st.session_state.expenses_db = load_or_seed("expenses.csv", SEED_EXPENSES)

if 'authenticated_user' not in st.session_state:
    st.session_state.authenticated_user = None
if 'user_role' not in st.session_state:
    st.session_state.user_role = None

# Sidebar Navigation
st.sidebar.title("🥛 MilkSync Platform")

if st.session_state.authenticated_user:
    st.sidebar.success(f"Logged in as: **{st.session_state.user_role}**")
    if st.sidebar.button("🔒 Logout"):
        st.session_state.authenticated_user = None
        st.session_state.user_role = None
        st.rerun()

if st.session_state.authenticated_user is None:
    portal_choice = st.sidebar.radio("Select Interface Portal", ["🧑‍🌾 Farmer Login / Signup", "🏭 Operator Login", "🏛️ Govt Analytics Dashboard"])
    
    if portal_choice == "🧑‍🌾 Farmer Login / Signup":
        tab_login, tab_signup = st.tabs(["🔑 Login", "📝 New Farmer Registration"])
        
        with tab_login:
            st.subheader("Farmer Portal Login")
            f_phone = st.text_input("Registered Phone Number")
            f_pass = st.text_input("Password", type="password")
            if st.button("Login as Farmer"):
                user = authenticate_farmer(f_phone, f_pass)
                if user:
                    st.session_state.current_user = user
                    st.session_state.authenticated_user = user['farmer_id']
                    st.session_state.user_role = "Farmer"
                    st.rerun()
                else:
                    st.error("Invalid phone number or password.")
                    
        with tab_signup:
            st.subheader("New Farmer Onboarding")
            with st.form("signup_form"):
                s_name = st.text_input("Full Name")
                s_phone = st.text_input("Phone Number")
                s_pass = st.text_input("Create Password", type="password")
                s_addr = st.text_area("Address")
                s_dist = st.selectbox("District", ["Pune", "Kolhapur", "Sangli"])
                
                centers = st.session_state.centers_db[st.session_state.centers_db['district'] == s_dist]
                c_options = {r['center_name']: r['center_id'] for _, r in centers.iterrows()}
                s_center_label = st.selectbox("Assign Collection Center", list(c_options.keys()))
                s_cattle = st.number_input("Registered Cattle Count", min_value=1, value=2)
                
                if st.form_submit_button("Submit Registration"):
                    cid = c_options[s_center_label]
                    success = register_farmer(s_name, s_phone, s_pass, s_addr, s_dist, cid, int(s_cattle))
                    if success:
                        st.success("Registration submitted! Account is pending approval by center operator.")
                    else:
                        st.error("Phone number already registered.")

    elif portal_choice == "🏭 Operator Login":
        st.subheader("Collection Center Operator Authentication")
        c_options = {f"{r['center_name']} ({r['district']})": r['center_id'] for _, r in st.session_state.centers_db.iterrows()}
        selected_c_label = st.selectbox("Select Center", list(c_options.keys()))
        op_pass = st.text_input("Operator Passcode", type="password")
        
        if st.button("Login as Operator"):
            cid = c_options[selected_c_label]
            user = authenticate_operator(cid, op_pass)
            if user:
                st.session_state.current_user = user
                st.session_state.authenticated_user = user['center_id']
                st.session_state.user_role = "Operator"
                st.rerun()
            else:
                st.error("Invalid operator passcode.")

    elif portal_choice == "🏛️ Govt Analytics Dashboard":
        render_govt_portal()

else:
    if st.session_state.user_role == "Farmer":
        render_farmer_portal()
    elif st.session_state.user_role == "Operator":
        render_operator_portal()