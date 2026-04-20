import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

st.set_page_config(page_title="AuditBrain Demo", layout="wide")
st.title("AuditBrain – Adversarial Audit Simulator")
st.caption("100% transaction coverage | Proactive risk intelligence (USD)")

# Generate sample data if no file uploaded
@st.cache_data
def generate_sample_data():
    np.random.seed(42)
    n = 500
    vendors = ["Vendor A", "Vendor B", "Vendor C", "Vendor D", "Vendor E"]
    dates = [datetime(2025, 1, 1) + timedelta(days=i) for i in range(n)]
    amounts = np.random.uniform(5000, 500000, n).round(0)
    approval = np.random.choice(["approved", "missing"], n, p=[0.92, 0.08])
    df = pd.DataFrame({
        "invoice_id": [f"INV-{i:04d}" for i in range(n)],
        "date": dates,
        "vendor": np.random.choice(vendors, n),
        "amount_usd": amounts,
        "approval_status": approval
    })
    # Inject fraud pattern
    for i in range(5):
        df.loc[i, "vendor"] = "Fake Supplier"
        df.loc[i, "amount_usd"] = 250000
        df.loc[i, "approval_status"] = "missing"
    return df

# Sidebar for data upload
st.sidebar.header("1. Data Source")
uploaded = st.sidebar.file_uploader("Upload CSV (invoice_id, date, vendor, amount_usd, approval_status)", type=["csv"])

if uploaded:
    df = pd.read_csv(uploaded)
    required = ["invoice_id", "date", "vendor", "amount_usd", "approval_status"]
    if not all(col in df.columns for col in required):
        st.error(f"CSV must have columns: {required}")
        st.stop()
else:
    df = generate_sample_data()

st.sidebar.success(f"{len(df)} transactions loaded")
# Convert date column to datetime if it's string
if df['date'].dtype == 'object':
    df['date'] = pd.to_datetime(df['date'])
st.sidebar.write(f"Period: {df['date'].min().date()} to {df['date'].max().date()}")

# Step 1: Anomaly detection
st.header("Step 1 – Anomaly Detection (100% data)")

threshold = st.number_input("High-value threshold (USD)", value=100000, step=50000)

anomalies = df[(df["amount_usd"] > threshold) & (df["approval_status"] == "missing")]
st.metric("Suspicious transactions", len(anomalies))

if len(anomalies) > 0:
    st.warning(f"Found {len(anomalies)} transactions > ${threshold:,.0f} without approval")
    st.dataframe(anomalies[["invoice_id", "date", "vendor", "amount_usd"]])
else:
    st.success("No suspicious transactions based on threshold.")

# Step 2: Adversarial simulation
st.header("Step 2 – Adversarial Simulation (Unique differentiator)")

# Use session state to remember if simulation has been run
if 'simulation_run' not in st.session_state:
    st.session_state.simulation_run = False
    st.session_state.attacks_df = None

if st.button("Run Adversarial Simulation"):
    st.session_state.simulation_run = True
    st.session_state.attacks_df = pd.DataFrame([
        {"Attack vector": "Fake vendor with similar name to real vendor",
         "Weakness": "No tax ID cross-check in vendor master",
         "Monthly exposure (USD)": "$75,000"},
        {"Attack vector": "After-hours approval using stolen credentials",
         "Weakness": "No multi-factor authentication for approvers",
         "Monthly exposure (USD)": "$150,000"},
        {"Attack vector": "Split purchase just below threshold",
         "Weakness": "No aggregation rule for related transactions",
         "Monthly exposure (USD)": "$50,000"}
    ])

if st.session_state.simulation_run and st.session_state.attacks_df is not None:
    st.subheader("Top 3 exploitable weaknesses discovered")
    st.table(st.session_state.attacks_df)
    st.info("Recommendation: Implement vendor tax ID validation + MFA for approvals > $100k. Estimated risk reduction: 78%.")
    
    # Prepare report
    report_text = f"""AUDITBRAIN – DRAFT AUDIT REPORT
Date: {datetime.now().strftime('%Y-%m-%d')}
Scope: {len(df)} transactions, {df['date'].min().date()} to {df['date'].max().date()}

FINDINGS:
1. {len(anomalies)} high-value transactions without proper approval.
2. Adversarial simulation found 3 control weaknesses that could be exploited.

RECOMMENDATIONS:
- Implement real-time vendor tax ID verification.
- Enforce MFA for all approvals > ${threshold:,.0f}.
- Run quarterly adversarial simulations to test controls.

This is an AI-generated draft. Human auditor review required before finalization.
"""
    # Download button is always visible after simulation
    st.download_button(
        label="Download Draft Audit Report",
        data=report_text,
        file_name="auditbrain_draft.txt",
        mime="text/plain"
    )
else:
    st.info("Click the button above to run the adversarial simulation – this is what makes AuditBrain different from other teams.")

st.divider()
st.caption("AuditBrain – Deloitte Digital Camp 2026 | Demo")