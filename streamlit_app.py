import streamlit as st
import pandas as pd
import random
import plotly.express as px
from datetime import datetime, timedelta

# ==========================================
# 1. UI SETUP & BRANDING
# ==========================================
st.set_page_config(page_title="Konecranes OTD Optimizer", layout="wide")
st.markdown("<div style='text-align: center; color: #FFD700; font-size: 18px; font-weight: bold; font-family: monospace; letter-spacing: 3px;'>WAKANDA FOREVER</div>", unsafe_allow_html=True)

st.title("Konecranes OTD Simulation Platform")
st.write("Comparing the old system against the Wakanda 2.0.")

# ==========================================
# 2. DATA DEFINITIONS & PROFILES
# ==========================================
supplier_profiles = {
    "Nordic Steel Works": {"Commodity": "Steel Structures", "Incoterm": "FCA", "Base_Prob": 0.15, "Base_Fine": 600},
    "Siemens Drives": {"Commodity": "Heavy Motors", "Incoterm": "DAP", "Base_Prob": 0.20, "Base_Fine": 800},
    "Taiwan Semi": {"Commodity": "Microchips", "Incoterm": "FCA", "Base_Prob": 0.35, "Base_Fine": 400},
    "Global Hydraulics": {"Commodity": "Hydraulic Pumps", "Incoterm": "DDP", "Base_Prob": 0.25, "Base_Fine": 500}
}

root_causes = [
    {"cause": "Production Capacity Issue", "type": "Supplier"},
    {"cause": "Quality QA/QC Failure", "type": "Supplier"},
    {"cause": "Raw Material Shortage", "type": "Supplier"},
    {"cause": "Port Congestion / Vessel Delay", "type": "Logistics"},
    {"cause": "Customs Clearance Hold", "type": "Logistics"},
    {"cause": "Extreme Weather / Typhoon", "type": "Force Majeure"}
]

# ==========================================
# 3. SIDEBAR CONTROL PANEL
# ==========================================
st.sidebar.header("Simulation Control Panel")

sim_mode = st.sidebar.selectbox(
    "Select Simulation Mode:",
    [
        "Old System (Baseline)", 
        "Wakanda System 2.0", 
        "Head-to-Head Comparison"
    ]
)

sup_filter = st.sidebar.selectbox(
    "Select View (Drill-down Analysis):",
    ["All Suppliers"] + list(supplier_profiles.keys())
)

orders_per_day = st.sidebar.slider("Daily Average Orders", 10, 30, 15)
learning_rate = st.sidebar.slider("Supplier Learning Rate (%)", 5, 30, 15)
run_btn = st.sidebar.button("Run 90-Day Simulation")

# ==========================================
# 4. SIMULATION ENGINE
# ==========================================
if run_btn:
    random.seed(42) # Absolute fairness between modes
    
    data = []
    start_date = datetime(2024, 1, 1)
    current_probs = {name: info["Base_Prob"] for name, info in supplier_profiles.items()}
    
    for day in range(90):
        current_date = start_date + timedelta(days=day)
        
        for _ in range(orders_per_day):
            sup_name = random.choice(list(supplier_profiles.keys()))
            sup_info = supplier_profiles[sup_name]
            
            event_seed = random.random()
            days_late_shared = random.randint(1, 21)
            issue_shared = random.choice(root_causes)

            # --- OLD SYSTEM (Baseline - Blindly blames supplier) ---
            is_delayed_old = event_seed < sup_info["Base_Prob"]
            old_days = days_late_shared if is_delayed_old else 0
            old_penalty = old_days * sup_info['Base_Fine'] if is_delayed_old else 0
            old_action = "Financial Penalty (Default)" if is_delayed_old else "None"
            old_accountable = "Supplier (Default Fault)" if is_delayed_old else "None"
            
            # --- WAKANDA SYSTEM 2.0 (Intelligent & Tiered) ---
            is_delayed_new = event_seed < current_probs[sup_name]
            
            new_penalty, new_days = 0, 0
            new_action, new_accountable, new_cause = "None", "None", "None"
            
            if is_delayed_new:
                new_days = days_late_shared
                new_cause = issue_shared['cause']
                new_accountable = issue_shared['type']
                
                # Incoterms check
                if issue_shared['type'] == 'Logistics':
                    if sup_info['Incoterm'] in ['DAP', 'DDP']:
                        new_accountable = 'Supplier (Transit Liability)'
                    elif sup_info['Incoterm'] in ['FCA']:
                        new_accountable = 'Konecranes Freight Forwarder'
                
                # Tiered Penalties
                if new_accountable == 'Force Majeure':
                    new_action = "Exempt (Act of God)"
                elif new_accountable == 'Konecranes Freight Forwarder':
                    new_action = "Freight Claim"
                    new_penalty = new_days * 200
                else: 
                    if new_days <= 3:
                        new_action = "Tier 1: Warning & 8D"
                    elif new_days <= 14:
                        new_action = "Tier 2: Financial Penalty"
                        new_penalty = new_days * sup_info['Base_Fine']
                        current_probs[sup_name] = max(0.05, current_probs[sup_name] * (1 - (learning_rate/100)))
                    else:
                        new_action = "Tier 3: Termination Review"
                        new_penalty = new_days * sup_info['Base_Fine'] * 1.5
                        current_probs[sup_name] = max(0.05, current_probs[sup_name] * 0.5)

            # Store generic clear keys to avoid UI clutter
            data.append({
                "Date": current_date,
                "Order_ID": f"KC-PO-{10000 + day * 100 + _}",
                "Supplier": sup_name,
                "Incoterm": sup_info['Incoterm'],
                "True_Root_Cause": issue_shared['cause'] if is_delayed_old or is_delayed_new else "None",
                # Old System Data
                "Old_Delayed": 1 if is_delayed_old else 0,
                "Old_Days": old_days,
                "Old_Accountable": old_accountable,
                "Old_Action": old_action,
                "Old_Penalty": old_penalty,
                # New System Data
                "New_Delayed": 1 if is_delayed_new else 0,
                "New_Days": new_days,
                "New_Accountable": new_accountable,
                "New_Action": new_action,
                "New_Penalty": new_penalty
            })

    df = pd.DataFrame(data)
    df_filtered = df if sup_filter == "All Suppliers" else df[df['Supplier'] == sup_filter]

    # ==========================================
    # 5. DASHBOARD: OTD% TRENDLINE
    # ==========================================
    st.header(f"📊 Dashboard: {sim_mode}")
    
    st.subheader("On-Time Delivery (OTD%) Trendline")
    daily_stats = df_filtered.groupby('Date').agg(
        Total=('Supplier', 'count'),
        Old_D=('Old_Delayed', 'sum'),
        New_D=('New_Delayed', 'sum')
    ).reset_index()
    
    # Safe division to prevent division by zero errors
    daily_stats['Old_OTD'] = daily_stats.apply(lambda row: ((row['Total'] - row['Old_D']) / row['Total'] * 100) if row['Total'] > 0 else 100, axis=1)
    daily_stats['New_OTD'] = daily_stats.apply(lambda row: ((row['Total'] - row['New_D']) / row['Total'] * 100) if row['Total'] > 0 else 100, axis=1)
    daily_stats['Old_Avg'] = daily_stats['Old_OTD'].rolling(7, min_periods=1).mean()
    daily_stats['New_Avg'] = daily_stats['New_OTD'].rolling(7, min_periods=1).mean()

    if "Old System" in sim_mode:
        fig_otd = px.line(daily_stats, x='Date', y='Old_Avg', title="Old System OTD% Performance", color_discrete_sequence=["#ef553b"])
    elif "Wakanda System" in sim_mode:
        fig_otd = px.line(daily_stats, x='Date', y='New_Avg', title="Wakanda System 2.0 OTD% Performance", color_discrete_sequence=["#00cc96"])
    else:
        fig_otd = px.line(daily_stats, x='Date', y=['Old_Avg', 'New_Avg'], title="Comparison: Old vs. Wakanda 2.0",
                          color_discrete_map={"Old_Avg": "#ef553b", "New_Avg": "#00cc96"})
    st.plotly_chart(fig_otd, use_container_width=True)

    # ==========================================
    # 6. DELIVERY ACCURACY & RISK ANALYSIS
    # ==========================================
    c1, c2 = st.columns(2)
    
    with c1:
        st.subheader("Delivery Accuracy (OTD%) by Supplier")
        sup_accuracy = df.groupby('Supplier').agg(
            Total=('Supplier', 'count'),
            Old_D=('Old_Delayed', 'sum'),
            New_D=('New_Delayed', 'sum')
        ).reset_index()
        
        sup_accuracy['Old_OTD'] = ((sup_accuracy['Total'] - sup_accuracy['Old_D']) / sup_accuracy['Total']) * 100
        sup_accuracy['New_OTD'] = ((sup_accuracy['Total'] - sup_accuracy['New_D']) / sup_accuracy['Total']) * 100

        if "Old System" in sim_mode:
            fig_acc = px.bar(sup_accuracy, x='Supplier', y='Old_OTD', color_discrete_sequence=["#ef553b"])
        elif "Wakanda System" in sim_mode:
            fig_acc = px.bar(sup_accuracy, x='Supplier', y='New_OTD', color_discrete_sequence=["#00cc96"])
        else:
            fig_acc = px.bar(sup_accuracy.melt(id_vars='Supplier', value_vars=['Old_OTD', 'New_OTD']), 
                             x='Supplier', y='value', color='variable', barmode='group',
                             color_discrete_map={'Old_OTD': '#ef553b', 'New_OTD': '#00cc96'})
        st.plotly_chart(fig_acc, use_container_width=True)

    with c2:
        if "Old System" not in sim_mode:
            st.subheader("Risk Analysis: Delay Root Causes")
            df_new_delayed = df_filtered[df_filtered['New_Delayed'] == 1]
            if not df_new_delayed.empty:
                fig_risk = px.pie(df_new_delayed, names='True_Root_Cause', hole=0.4, 
                                 title=f"Root Causes for {sup_filter}")
                st.plotly_chart(fig_risk, use_container_width=True)
            else:
                st.info("No delays detected in the selected period for Wakanda System.")

    # ==========================================
    # 7. AUTOMATED RISK DETECTION (Wakanda 2.0)
    # ==========================================
    if "Old System" not in sim_mode:
        st.markdown("---")
        st.subheader("Automated Risk Detection")
        df_new_total_delayed = df[df['New_Delayed'] == 1]
        
        cards = st.columns(len(supplier_profiles))
        for idx, (name, info) in enumerate(supplier_profiles.items()):
            sup_data = df_new_total_delayed[df_new_total_delayed['Supplier'] == name]
            delays = len(sup_data)
            t3 = len(sup_data[sup_data['New_Action'] == 'Tier 3: Termination Review'])
            
            top_causes = sup_data['True_Root_Cause'].mode()
            cause = top_causes[0] if not top_causes.empty else "No Delays"
            
            with cards[idx]:
                if t3 > 3 or delays > 25:
                    st.error(f"🚨 **Critical: {name}**\n- Delays: {delays}\n- Tier 3: {t3}\n- Cause: {cause}\n\n**Action:** Immediate SAP Lead Time Adjustment.")
                elif delays > 10:
                    st.warning(f"⚠️ **Warning: {name}**\n- Delays: {delays}\n- Cause: {cause}\n\n**Action:** Audit Required.")
                else:
                    st.success(f"✅ **Stable: {name}**\n- Delays: {delays}\n- Performance Healthy.")

    # ==========================================
    # 8. ENFORCEMENT AUDIT LOGS
    # ==========================================
    st.markdown("---")
    
    # Styling function (with try/except for robust pandas version support)
    def style_dataframe(dataframe, color_mapping_func, subset_col):
        try:
            return dataframe.style.map(color_mapping_func, subset=[subset_col])
        except AttributeError:
            # Fallback for older Streamlit/Pandas environments
            return dataframe.style.applymap(color_mapping_func, subset=[subset_col])

    # 8A. Old System Audit Log
    if "Wakanda System" not in sim_mode:
        st.subheader("📋 Enforcement Audit Log (Old System)")
        st.markdown("*Note how the Old System assigns all blame to the Supplier regardless of the True Root Cause.*")
        
        # Safely extract and rename columns to be clean and identical
        df_old_delayed = df_filtered[df_filtered['Old_Delayed'] == 1]
        df_old_log = df_old_delayed[['Date', 'Order_ID', 'Supplier', 'Incoterm', 'True_Root_Cause', 'Old_Days', 'Old_Accountable', 'Old_Action', 'Old_Penalty']].copy()
        
        # Make the headers purely clean
        df_old_log.rename(columns={
            'Old_Days': 'Days', 
            'Old_Accountable': 'Accountable', 
            'Old_Action': 'Action', 
            'Old_Penalty': 'Penalty ($)'
        }, inplace=True)
        
        def color_old(val):
            return 'background-color: #ffe6e6; color: #cc0000' if 'Penalty' in str(val) else ''
            
        st.dataframe(style_dataframe(df_old_log.sort_values('Date', ascending=False), color_old, 'Action'), use_container_width=True)
        st.download_button("📥 Download Old System Log (CSV)", df_old_log.to_csv(index=False), "old_system_audit_log.csv", "text/csv", key="old_csv")

    # 8B. Wakanda System Audit Log
    if "Old System" not in sim_mode:
        st.subheader("📋 Enforcement Audit Log (Wakanda 2.0)")
        st.markdown("*Intelligent routing of accountability based on Incoterms and continuous learning.*")
        
        log_filter = st.selectbox("Filter Log by Action:", ["All", "Tier 1: Warning & 8D", "Tier 2: Financial Penalty", "Tier 3: Termination Review", "Freight Claim", "Exempt (Act of God)"])
        
        # Safely extract and rename columns to be clean and identical
        df_new_delayed = df_filtered[df_filtered['New_Delayed'] == 1]
        df_new_log = df_new_delayed[['Date', 'Order_ID', 'Supplier', 'Incoterm', 'True_Root_Cause', 'New_Days', 'New_Accountable', 'New_Action', 'New_Penalty']].copy()
        
        # Make the headers purely clean (Matches the Old System format exactly)
        df_new_log.rename(columns={
            'New_Days': 'Days', 
            'New_Accountable': 'Accountable', 
            'New_Action': 'Action', 
            'New_Penalty': 'Penalty ($)'
        }, inplace=True)
        
        if log_filter != "All":
            df_new_log = df_new_log[df_new_log['Action'].str.contains(log_filter.split(":")[0])]

        def color_new(val):
            if 'Tier 3' in str(val): return 'background-color: #ff4b4b; color: white'
            if 'Tier 2' in str(val): return 'background-color: #ffad15; color: black'
            if 'Tier 1' in str(val): return 'background-color: #fce83a; color: black'
            return ''
        
        st.dataframe(style_dataframe(df_new_log.sort_values('Date', ascending=False), color_new, 'Action'), use_container_width=True)
        st.download_button("📥 Download Wakanda Log (CSV)", df_new_log.to_csv(index=False), "wakanda_audit_log.csv", "text/csv", key="wak_csv")

else:
    st.info("Use the Sidebar to set simulation and 'Run'.")
