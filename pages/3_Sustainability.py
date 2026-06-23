import streamlit as st
import pandas as pd
import plotly.express as px
import io
import sys, os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from lib.mock_data import SCRAP_DF, TRANSACTIONS_DF

st.set_page_config(page_title="Sustainability — ScrapSync", page_icon="🌱", layout="wide")

st.title("🌱 Sustainability Dashboard")
st.caption("Circular economy metrics and ESR certification evidence")

df = SCRAP_DF.copy()
txns = TRANSACTIONS_DF.copy()

# ── Circularity metrics ────────────────────────────────────────────────────────
total_kg = df["quantity_kg"].sum()
sold_kg = df[df["status"] == "sold"]["quantity_kg"].sum()
reused_kg = df[df["status"] == "reserved"]["quantity_kg"].sum()
discarded_kg = df[df["status"] == "discarded"]["quantity_kg"].sum()
circularity = round((sold_kg + reused_kg) / total_kg * 100, 1) if total_kg else 0

st.subheader("Circularity KPIs")
k1, k2, k3, k4 = st.columns(4)
k1.metric("Circularity Rate", f"{circularity}%", delta=f"+{circularity - 58:.1f}% vs industry avg")
k2.metric("Sold / Reused (kg)", f"{sold_kg + reused_kg:.0f}")
k3.metric("Discarded (kg)", f"{discarded_kg:.0f}")
k4.metric("Total Logged (kg)", f"{total_kg:.0f}")

st.divider()

# ── Monthly trend chart ────────────────────────────────────────────────────────
st.subheader("Monthly Waste Outcomes")
df["month"] = pd.to_datetime(df["created_at"]).dt.to_period("M").astype(str)
monthly = df.groupby(["month", "status"])["quantity_kg"].sum().reset_index()
fig = px.area(monthly, x="month", y="quantity_kg", color="status",
              color_discrete_map={
                  "sold": "#2E7D32",
                  "available": "#1A237E",
                  "reserved": "#FFA726",
                  "discarded": "#EF5350",
              },
              labels={"quantity_kg": "kg", "month": "Month"})
fig.update_layout(height=350)
st.plotly_chart(fig, use_container_width=True)

st.divider()

# ── Transaction history for ESR ────────────────────────────────────────────────
st.subheader("Transaction History — ESR Evidence")
st.caption("All recorded material sales. Use this report as documented evidence for ESR certification.")

txns["total_value"] = txns["quantity_kg"] * txns["price_per_kg"]
display = txns[["date", "material_type", "quantity_kg", "buyer", "price_per_kg", "total_value", "outcome"]]
st.dataframe(display.sort_values("date", ascending=False), use_container_width=True, hide_index=True)

total_revenue = txns["total_value"].sum()
st.success(f"Total revenue from scrap sales: **${total_revenue:,.2f} MXN**")

# ── CSV Export ─────────────────────────────────────────────────────────────────
st.divider()
st.subheader("Export for ESR Certification")

csv_buffer = io.StringIO()
export_df = display.copy()
export_df.to_csv(csv_buffer, index=False)

st.download_button(
    label="⬇️ Download Transaction Report (CSV)",
    data=csv_buffer.getvalue(),
    file_name="scrapsync_esr_report.csv",
    mime="text/csv",
    use_container_width=True,
    type="primary",
)
st.caption("This CSV can be attached to your Socially Responsible Company (ESR) certification application.")
