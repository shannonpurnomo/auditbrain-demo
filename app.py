import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

st.set_page_config(page_title="AuditBrain Demo", layout="wide")
st.title("AuditBrain – Adversarial Audit Simulator")
st.caption("100% transaction coverage | Proactive risk intelligence (USD)")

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
    for i in range(5):
        df.loc[i, "vendor"] = "Fake Supplier"
        df.loc[i, "amount_usd"] = 250000
        df.loc[i, "approval_status"] = "missing"
    return df

uploaded = st.sidebar.file_uploader("Upload CSV", type=["csv"])
if uploaded:
    df = pd.read_csv(uploaded)
    required = ["invoice_id", "date", "vendor", "amount_usd", "approval_status"]
    if not all(col in df.columns for col in required):
        st.error(f"CSV must have columns: {required}")
        st.stop()
    if df['date'].dtype == 'object':
        df['date'] = pd.to_datetime(df['date'])
else:
    df = generate_sample_data()

st.sidebar.success(f"{len(df)} transactions loaded")
st.sidebar.write(f"Period: {df['date'].min().date()} to {df['date'].max().date()}")

threshold = st.number_input("High-value threshold (USD)", value=100000, step=50000)
anomalies = df[(df["amount_usd"] > threshold) & (df["approval_status"] == "missing")]
st.metric("Suspicious transactions", len(anomalies))
if len(anomalies) > 0:
    st.warning(f"Found {len(anomalies)} transactions > ${threshold:,.0f} without approval")
    st.dataframe(anomalies[["invoice_id", "date", "vendor", "amount_usd"]])
else:
    st.success("No suspicious transactions.")

st.header("Adversarial Simulation (Dynamic)")

# Hitung exposure berdasarkan threshold dan jumlah transaksi rawan
total_high_value = len(df[df["amount_usd"] > threshold])
exposure_base = total_high_value * 5000  # USD
exposure_fake = exposure_base * 0.3
exposure_after = exposure_base * 0.6
exposure_split = exposure_base * 0.2

if st.button("Run Adversarial Simulation"):
    attacks = pd.DataFrame([
        {"Attack vector": "Fake vendor with similar name",
         "Weakness": "No tax ID cross-check",
         "Monthly exposure (USD)": f"${exposure_fake:,.0f}"},
        {"Attack vector": "After-hours approval",
         "Weakness": "No MFA",
         "Monthly exposure (USD)": f"${exposure_after:,.0f}"},
        {"Attack vector": "Split purchase under threshold",
         "Weakness": "No aggregation rule",
         "Monthly exposure (USD)": f"${exposure_split:,.0f}"}
    ])
    st.subheader("Exploitable weaknesses discovered")
    st.table(attacks)
    st.info(f"Recommendation: Implement vendor tax ID validation + MFA for approvals > ${threshold:,.0f}.")
    
    report = f"""AUDITBRAIN DRAFT REPORT
Date: {datetime.now().strftime('%Y-%m-%d')}
Scope: {len(df)} transactions
Findings: {len(anomalies)} high-value transactions without approval.
Adversarial simulation found 3 control weaknesses with total estimated monthly exposure ${exposure_base:,.0f}.
Recommendations: ... (truncated)
"""
    st.download_button("Download Draft Report", report, file_name="auditbrain_draft.txt")
else:
    st.info("Click to run dynamic adversarial simulation based on current threshold.")
