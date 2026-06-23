import streamlit as st
import pandas as pd
import sys, os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from lib.claude_client import predict_scrap
from lib.mock_data import SCRAP_DF

st.set_page_config(page_title="Predict — ScrapSync", page_icon="🤖", layout="centered")

st.title("🤖 AI Production Prediction")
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
    submitted = st.form_submit_button("Predict Scrap Output ✨", use_container_width=True, type="primary")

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

        grade_color = {"A": "🟢", "B": "🟡", "C": "🔴"}.get(result.get("grade", "B"), "⚪")
        conf_color = {"high": "🟢", "medium": "🟡", "low": "🔴"}.get(result.get("confidence", "medium"), "⚪")

        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Predicted Scrap", f"{result.get('predicted_kg', 0):.1f} kg")
        k2.metric("Scrap Type", result.get("scrap_type", primary_material))
        k3.metric("Expected Grade", f"{grade_color} {result.get('grade', 'B')}")
        k4.metric("Confidence", f"{conf_color} {result.get('confidence', 'medium').capitalize()}")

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
            st.markdown(f"- 🎯 **{seg}** manufacturers")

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
