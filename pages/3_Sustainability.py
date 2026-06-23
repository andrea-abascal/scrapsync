import streamlit as st
import pandas as pd
import plotly.express as px
import io
import sys, os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from lib.sidebar import render_sidebar
from lib.icons import icon_title, icon_img
from lib.mock_data import SCRAP_DF, TRANSACTIONS_DF

st.set_page_config(page_title="Sustainability — ScrapSync", page_icon="images/logo_S.png", layout="wide")
render_sidebar()
st.image("images/banner.png", use_container_width=True)

st.markdown(icon_title("icon_leaf", "Sustainability Dashboard"), unsafe_allow_html=True)
st.caption("Circular economy metrics and ESR certification evidence")

df = SCRAP_DF.copy()
txns = TRANSACTIONS_DF.copy()

# ── Circularity metrics ────────────────────────────────────────────────────────
total_kg = df["quantity_kg"].sum()
sold_kg = df[df["status"] == "sold"]["quantity_kg"].sum()
reused_kg = df[df["status"] == "reserved"]["quantity_kg"].sum()
discarded_kg = df[df["status"] == "discarded"]["quantity_kg"].sum()
circularity = round((sold_kg + reused_kg) / total_kg * 100, 1) if total_kg else 0

delta = circularity - 20
delta_sign = "+" if delta >= 0 else ""
delta_color = "#22C55E" if delta >= 0 else "#EF5350"

st.markdown(f"""
<style>
.kpi-grid-sust {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 16px;
    margin: 8px 0 24px 0;
}}
.kpi-card-sust {{
    background: #ffffff;
    border-radius: 12px;
    padding: 20px 24px 18px 24px;
    box-shadow: 0 2px 12px rgba(0,0,0,0.07);
    border-left: 5px solid #1A237E;
}}
.kpi-label-sust {{
    font-size: 13px;
    font-weight: 700;
    color: #6B7280;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    margin-bottom: 8px;
}}
.kpi-value-sust {{
    font-size: 34px;
    font-weight: 800;
    color: #1A237E;
    line-height: 1.1;
}}
.kpi-delta {{
    font-size: 12px;
    font-weight: 600;
    margin-top: 6px;
    color: {delta_color};
}}
</style>
<div class="kpi-grid-sust">
    <div class="kpi-card-sust" style="border-color:#22C55E;">
        <div class="kpi-label-sust">Circularity Rate</div>
        <div class="kpi-value-sust">{circularity}%</div>
        <div class="kpi-delta">{delta_sign}{delta:.1f}% vs industry avg</div>
    </div>
    <div class="kpi-card-sust" style="border-color:#3B82F6;">
        <div class="kpi-label-sust">Sold / Reused (kg)</div>
        <div class="kpi-value-sust">{sold_kg + reused_kg:.0f}</div>
    </div>
    <div class="kpi-card-sust" style="border-color:#EF5350;">
        <div class="kpi-label-sust">Discarded (kg)</div>
        <div class="kpi-value-sust">{discarded_kg:.0f}</div>
    </div>
    <div class="kpi-card-sust" style="border-color:#1A237E;">
        <div class="kpi-label-sust">Total Logged (kg)</div>
        <div class="kpi-value-sust">{total_kg:.0f}</div>
    </div>
</div>
""", unsafe_allow_html=True)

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
    label="Download Transaction Report (CSV)",
    data=csv_buffer.getvalue(),
    file_name="scrapsync_esr_report.csv",
    mime="text/csv",
    use_container_width=True,
    type="primary",
)
st.caption("This CSV can be attached to your Socially Responsible Company (ESR) certification application.")
