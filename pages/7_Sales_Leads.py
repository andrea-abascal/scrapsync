import streamlit as st
import pandas as pd
import sys, os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from lib.claude_client import match_buyers
from lib.mock_data import SCRAP_DF, BUYERS_DF

st.set_page_config(page_title="Sales Leads — ScrapSync", page_icon="💼", layout="wide")

st.title("💼 Sales Leads")
st.caption("AI-powered buyer recommendations for your current available inventory")

df = SCRAP_DF[SCRAP_DF["status"] == "available"].copy()
buyers = BUYERS_DF.copy()

col1, col2 = st.columns(2)
col1.metric("Available Batches", len(df))
col2.metric("Registered Buyers", len(buyers))

st.divider()

if st.button("🤖 Generate Buyer Recommendations", use_container_width=True, type="primary"):
    scrap_summary = df.groupby("material_type").agg(
        total_kg=("quantity_kg", "sum"),
        grades=("ai_grade", lambda x: ", ".join(x.unique())),
        reuse=("ai_predicted_reuse", lambda x: x.mode()[0]),
    ).reset_index().to_string()

    buyers_summary = buyers[["company", "type", "materials", "city"]].to_string()

    with st.spinner("Matching inventory to buyers..."):
        recommendations = match_buyers(scrap_summary, buyers_summary)

    st.subheader("Top Buyer Recommendations")
    for i, rec in enumerate(recommendations, 1):
        with st.container(border=True):
            col1, col2, col3 = st.columns([1, 4, 2])
            with col1:
                score = rec.get("score", 0)
                color = "#2E7D32" if score >= 85 else "#FFA726" if score >= 70 else "#EF5350"
                st.markdown(
                    f'<div style="background:{color};border-radius:50%;width:60px;height:60px;'
                    f'display:flex;align-items:center;justify-content:center;'
                    f'color:white;font-weight:bold;font-size:18px;">{score}</div>',
                    unsafe_allow_html=True,
                )
            with col2:
                st.markdown(f"**#{i} — {rec.get('buyer', 'Unknown')}**")
                st.caption(rec.get("reason", ""))
            with col3:
                st.button(f"Contact Buyer", key=f"contact_{i}", type="primary", use_container_width=True)

st.divider()

# ── Registered buyers directory ────────────────────────────────────────────────
st.subheader("Registered Buyer Directory")
for _, buyer in buyers.iterrows():
    with st.container(border=True):
        col1, col2, col3 = st.columns([3, 2, 2])
        with col1:
            st.markdown(f"**{buyer['company']}** — {buyer['name']}")
            st.caption(f"📍 {buyer['city']} · {buyer['type']}")
        with col2:
            mats = buyer["materials"] if isinstance(buyer["materials"], list) else [buyer["materials"]]
            st.caption(f"Interested in: {', '.join(mats)}")
            st.caption(f"Radius: {buyer['radius_km']} km")
        with col3:
            if st.button("Contact", key=f"dir_{buyer['id']}", use_container_width=True):
                st.success(f"Contact request sent to {buyer['company']}!")
