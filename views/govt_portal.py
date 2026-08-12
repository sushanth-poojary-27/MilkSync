import streamlit as st
import pandas as pd
import plotly.express as px

def render_govt_portal():
    st.title("🏛️ Regional Federation & Government Audit Portal")
    st.caption("🔒 **READ-ONLY AUDIT ACCESS:** Multi-district yield compliance, census tracking, and fraud monitoring.")
    
    df_col = st.session_state.collections_db
    df_farmers = st.session_state.farmers_db
    df_centers = st.session_state.centers_db
    
    # Overview Metrics
    tot_vol = df_col['liters'].sum() if not df_col.empty else 0.0
    tot_cattle = df_farmers['registered_cattle_count'].sum() if not df_farmers.empty else 1
    anomalies = len(df_col[df_col['status'].str.contains("Anomaly")]) if not df_col.empty else 0
    
    g1, g2, g3, g4 = st.columns(4)
    g1.metric("Regional Collection", f"{tot_vol:.1f} L")
    g2.metric("Registered Herd Census", f"{tot_cattle} Cattle")
    g3.metric("Average Yield / Cow", f"{(tot_vol / max(1, tot_cattle)):.1f} L")
    g4.metric("Adulteration Alerts", f"{anomalies} Flags")
    
    st.markdown("---")
    
    col_left, col_right = st.columns([1.2, 1])
    
    with col_left:
        st.subheader("⚠️ Synthetic Milk Fraud Audit Queue")
        flagged = df_col[df_col['status'].str.contains("Anomaly")] if not df_col.empty else pd.DataFrame()
        if not flagged.empty:
            st.error("Automated Anomaly Engine Flagged High-Risk Inflow Entries:")
            st.dataframe(flagged[['txn_id', 'farmer_id', 'center_id', 'liters', 'fat_percentage', 'status']], use_container_width=True)
        else:
            st.success("Zero biological anomaly flags across all districts.")
            
        csv_audit = df_col.to_csv(index=False).encode('utf-8')
        st.download_button("📥 Export Compliance Audit Report (CSV)", csv_audit, "Regional_Milk_Audit.csv", "text/csv")

    with col_right:
        st.subheader("District-Wise Collection Volume")
        if not df_col.empty:
            df_merged = df_col.merge(df_centers, on='center_id')
            dist_fig = px.bar(df_merged, x='district', y='liters', color='shift', title="Volume Share by District & Shift")
            st.plotly_chart(dist_fig, use_container_width=True)
        else:
            st.info("No regional data available yet.")