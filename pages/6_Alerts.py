import streamlit as st
import pandas as pd
import sys, os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from lib.mock_data import SCRAP_DF

st.set_page_config(page_title="Alerts — ScrapSync", page_icon="🔔", layout="centered")

st.title("🔔 Buyer Alerts")
st.caption("Get notified when materials you frequently buy become available")

if "alerts" not in st.session_state:
    st.session_state.alerts = []

# ── Create alert ───────────────────────────────────────────────────────────────
st.subheader("Set New Alert")
with st.form("alert_form"):
    col1, col2 = st.columns(2)
    with col1:
        material = st.selectbox("Material Type", ["Leather", "Synthetic", "Rubber", "Fabric"])
    with col2:
        min_qty = st.number_input("Minimum Quantity (kg)", min_value=1.0, value=20.0, step=5.0)
    max_distance = st.slider("Maximum Distance (km)", 10, 500, 150)
    submitted = st.form_submit_button("Save Alert 🔔", use_container_width=True, type="primary")

if submitted:
    alert = {
        "material": material,
        "min_qty_kg": min_qty,
        "max_distance_km": max_distance,
        "active": True,
    }
    st.session_state.alerts.append(alert)
    st.success(f"Alert set! You'll be notified when **{material} ≥ {min_qty} kg** within **{max_distance} km** becomes available.")

# ── Active alerts ──────────────────────────────────────────────────────────────
st.divider()
st.subheader("Your Active Alerts")

default_alerts = [
    {"material": "Leather", "min_qty_kg": 30.0, "max_distance_km": 100, "active": True},
    {"material": "Fabric", "min_qty_kg": 10.0, "max_distance_km": 200, "active": True},
]
all_alerts = default_alerts + st.session_state.alerts

if not all_alerts:
    st.info("No active alerts. Set one above.")
else:
    for i, alert in enumerate(all_alerts):
        with st.container(border=True):
            col1, col2, col3 = st.columns([2, 2, 1])
            col1.markdown(f"**{alert['material']}** — min {alert['min_qty_kg']} kg")
            col2.markdown(f"📍 Within {alert['max_distance_km']} km")
            col3.markdown("🟢 Active" if alert["active"] else "⚫ Paused")

# ── Matching listings ──────────────────────────────────────────────────────────
st.divider()
st.subheader("Matching Listings Right Now")
st.caption("Available inventory that matches your alerts")

df = SCRAP_DF[SCRAP_DF["status"] == "available"].copy()
matched = []
for alert in all_alerts:
    if not alert["active"]:
        continue
    matches = df[
        (df["material_type"] == alert["material"]) &
        (df["quantity_kg"] >= alert["min_qty_kg"])
    ].copy()
    matches["matched_alert"] = f"{alert['material']} ≥ {alert['min_qty_kg']} kg"
    matched.append(matches)

if matched:
    result = pd.concat(matched).drop_duplicates(subset=["id"])
    for _, row in result.iterrows():
        with st.container(border=True):
            col1, col2, col3 = st.columns([3, 2, 1])
            with col1:
                st.markdown(f"**{row['material_type']} — {row['color']}** ({row['quantity_kg']} kg)")
                st.caption(f"📍 {row.get('city', row.get('company', ''))} · Grade {row['ai_grade']} · {row['ai_predicted_reuse']}")
            with col2:
                st.caption(f"Matches: *{row['matched_alert']}*")
                st.caption(f"Listed: {row['created_at']}")
            with col3:
                st.button("Contact", key=f"contact_{row['id']}", type="primary")
    st.success(f"🔔 {len(result)} listing(s) match your current alerts!")
else:
    st.info("No matching listings right now. You'll be notified when new stock arrives.")
