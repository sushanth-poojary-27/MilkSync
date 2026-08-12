import sys
import os

# Root Path Guard (Fixes ModuleNotFoundError across sub-packages)
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import streamlit as st
import pandas as pd
from database.db import save_table

def authenticate_farmer(phone, password):
    """Validates farmer credentials."""
    df_farmers = st.session_state.farmers_db
    matched = df_farmers[(df_farmers['phone_number'].astype(str) == str(phone)) & (df_farmers['password'].astype(str) == str(password))]
    if not matched.empty:
        return matched.iloc[0].to_dict()
    return None

def register_farmer(full_name, phone, password, address, district, center_id, cattle_count):
    """Registers a new farmer and persists to disk."""
    df_farmers = st.session_state.farmers_db
    if str(phone) in df_farmers['phone_number'].astype(str).values:
        return False
    
    new_id = f"FARM-{100 + len(df_farmers) + 1}"
    new_record = {
        "farmer_id": new_id,
        "center_id": center_id,
        "full_name": full_name,
        "phone_number": str(phone),
        "password": str(password),
        "address": address,
        "district": district,
        "registered_cattle_count": int(cattle_count),
        "status": "PENDING"
    }
    st.session_state.farmers_db = pd.concat([st.session_state.farmers_db, pd.DataFrame([new_record])], ignore_index=True)
    save_table(st.session_state.farmers_db, "farmers.csv")
    return True

def authenticate_operator(center_id, passcode):
    """Validates collection center operator passcode."""
    centers = st.session_state.centers_db
    matched = centers[(centers['center_id'] == center_id) & (centers['operator_passcode'].astype(str) == str(passcode))]
    if not matched.empty:
        return matched.iloc[0].to_dict()
    return None