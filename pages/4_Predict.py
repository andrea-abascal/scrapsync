import streamlit as st
import pandas as pd
import sys, os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from lib.sidebar import render_sidebar
from lib.icons import icon_title, icon_img
from lib.claude_client import predict_scrap
from lib.mock_data import SCRAP_DF

st.set_page_config(page_title="Predict — ScrapSync", page_icon="images/logo_S.png", layout="centered")
render_sidebar()
st.image("images/banner.png", use_container_width=True)

st.markdown(icon_title("icon_brain", "AI Production Prediction"), unsafe_allow_html=True)
st.caption("Enter a new shoe model order and AI will predict scrap output and resale strategy")

df = SCRAP_DF.copy()

with st.form("predict_form"):
    st.subheader("New Production Order")
    col1, col2 = st.columns(2)
    with col1:
        model_name = st.text_input("Shoe Model Name *", placeholder="e.g. Urban Boot 2024")
    with col2:
        order_qty = st.number_input("Units to Produce *", min_value=1, max_value=100000, value=500, step=50)

    primary_material = st.selectbox("Primary Material *", ["Leather", "Synthetic", "Rubber", "Fabric"])

    from lib.icons import svg_b64 as _svg_b64
    _sparkle_w = _svg_b64("icon_sparkle_white")
    st.markdown(f"""
    <style>
    div[data-testid="stForm"] button[kind="primaryFormSubmit"] {{
        background-image: url("{_sparkle_w}");
        background-repeat: no-repeat;
        background-size: 18px 18px;
        background-position: calc(50% + 96px) center;
    }}
    </style>
    """, unsafe_allow_html=True)
    submitted = st.form_submit_button("Predict Scrap Output", use_container_width=True, type="primary")

if submitted:
    if not model_name:
        st.error("Shoe Model Name is required.")
    else:
        # Build historical summary for Claude
        similar = df[df["material_type"] == primary_material]
        avg_kg = similar["quantity_kg"].mean() if len(similar) else 15.0
        historical_summary = (
            f"Average scrap per batch: {avg_kg:.1f} kg. "
            f"Most common grade: {similar['ai_grade'].mode()[0] if len(similar) else 'B'}. "
            f"Most common reuse: {similar['ai_predicted_reuse'].mode()[0] if len(similar) else 'Accessories'}."
        )

        with st.spinner("Analyzing production data..."):
            result = predict_scrap(model_name, order_qty, primary_material, historical_summary)

        st.divider()
        st.subheader("Prediction Results")

        grade      = result.get("grade", "B")
        confidence = result.get("confidence", "medium").capitalize()
        pred_kg    = result.get("predicted_kg", 0)
        scrap_type = result.get("scrap_type", primary_material)

        grade_color = {"A": "#22C55E", "B": "#F59E0B", "C": "#EF5350"}.get(grade, "#9E9E9E")
        conf_color  = {"High": "#22C55E", "Medium": "#F59E0B", "Low": "#EF5350"}.get(confidence, "#9E9E9E")

        st.markdown(f"""
<style>
.kpi-grid-pred {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 16px;
    margin: 8px 0 20px 0;
}}
.kpi-card-pred {{
    background: #ffffff;
    border-radius: 12px;
    padding: 20px 24px 18px 24px;
    box-shadow: 0 2px 12px rgba(0,0,0,0.07);
    border-left: 5px solid #1A237E;
}}
.kpi-label-pred {{
    font-size: 13px;
    font-weight: 700;
    color: #6B7280;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    margin-bottom: 8px;
}}
.kpi-value-pred {{
    font-size: 30px;
    font-weight: 800;
    color: #1A237E;
    line-height: 1.1;
}}
</style>
<div class="kpi-grid-pred">
    <div class="kpi-card-pred" style="border-color:#3B82F6;">
        <div class="kpi-label-pred">Predicted Scrap</div>
        <div class="kpi-value-pred">{pred_kg:.1f} kg</div>
    </div>
    <div class="kpi-card-pred" style="border-color:#1A237E;">
        <div class="kpi-label-pred">Scrap Type</div>
        <div class="kpi-value-pred">{scrap_type}</div>
    </div>
    <div class="kpi-card-pred" style="border-color:{grade_color};">
        <div class="kpi-label-pred">Expected Grade</div>
        <div class="kpi-value-pred" style="color:{grade_color};">{grade}</div>
    </div>
    <div class="kpi-card-pred" style="border-color:{conf_color};">
        <div class="kpi-label-pred">Confidence</div>
        <div class="kpi-value-pred" style="color:{conf_color};">{confidence}</div>
    </div>
</div>
""", unsafe_allow_html=True)

        st.info(f"**AI Insight:** {result.get('note', '')}")

        st.subheader("Recommended Action")
        category = result.get("suggested_category", "Accessories")
        st.success(
            f"List this scrap under **{category}** on the marketplace. "
            f"Based on current buyer profiles, expect demand within 7–14 days."
        )

        # Show matching buyer types
        st.subheader("Likely Buyer Segments")
        buyer_map = {
            "Upholstery": ["Furniture", "Automotive"],
            "Accessories": ["Accessories", "Crafts"],
            "Crafts": ["Crafts", "Accessories"],
            "Automotive parts": ["Automotive"],
            "Packaging": ["Furniture", "Crafts"],
        }
        segments = buyer_map.get(category, ["Accessories"])
        for seg in segments:
            st.markdown(f"- **{seg}** manufacturers")

st.divider()
st.subheader("Historical Scrap Averages by Material")
hist = df.groupby("material_type").agg(
    avg_kg=("quantity_kg", "mean"),
    total_records=("id", "count"),
    most_common_grade=("ai_grade", lambda x: x.mode()[0]),
).reset_index().rename(columns={
    "material_type": "Material", "avg_kg": "Avg kg/batch",
    "total_records": "Records", "most_common_grade": "Typical Grade"
})
hist["Avg kg/batch"] = hist["Avg kg/batch"].round(1)
st.dataframe(hist, use_container_width=True, hide_index=True)
