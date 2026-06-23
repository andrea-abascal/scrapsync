import streamlit as st
import pandas as pd
import sys, os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from lib.sidebar import render_sidebar
from lib.icons import icon_title, icon_img
from lib.mock_data import SCRAP_DF

# Simulated supplier contacts keyed by company name
SUPPLIER_CONTACTS = {
    "Calzado León S.A.":       {"contact": "Ricardo Flores",  "email": "r.flores@calzadoleon.mx",      "phone": "+52 477 123 4567"},
    "Manufacturas Monterrey":  {"contact": "Ana Gutiérrez",   "email": "a.gutierrez@mfgmty.mx",         "phone": "+52 81 9876 5432"},
    "Footwear Guadalajara":    {"contact": "Luis Ramírez",    "email": "l.ramirez@footweargdl.mx",      "phone": "+52 33 3344 5566"},
}

st.set_page_config(page_title="Alerts — ScrapSync", page_icon="images/logo_S.png", layout="centered")
render_sidebar()
st.image("images/banner.png", use_container_width=True)

st.markdown(icon_title("icon_bell", "Buyer Alerts"), unsafe_allow_html=True)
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
    submitted = st.form_submit_button("Save Alert", use_container_width=True, type="primary")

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
            col2.markdown(f'{icon_img("icon_pin", 14)} Within {alert["max_distance_km"]} km', unsafe_allow_html=True)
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
                st.markdown(f'{icon_img("icon_pin", 14)} {row.get("city", row.get("company", ""))} · Grade {row["ai_grade"]} · {row["ai_predicted_reuse"]}', unsafe_allow_html=True)
            with col2:
                st.caption(f"Matches: *{row['matched_alert']}*")
                st.caption(f"Listed: {row['created_at']}")
            with col3:
                company = row.get("company", "")
                info = SUPPLIER_CONTACTS.get(company, {
                    "contact": "ScrapSync Team",
                    "email": "hello@scrapsync.mx",
                    "phone": "+52 477 000 0000",
                })
                with st.popover("Contact", use_container_width=True):
                    st.markdown(f"**{company}**")
                    st.divider()
                    st.markdown(f"👤 {info['contact']}")
                    st.markdown(f"📧 {info['email']}")
                    st.markdown(f"📱 {info['phone']}")
                    st.caption("This is simulated demo data.")
    st.success(f"{len(result)} listing(s) match your current alerts!")
else:
    st.info("No matching listings right now. You'll be notified when new stock arrives.")
