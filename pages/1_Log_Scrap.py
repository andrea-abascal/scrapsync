import streamlit as st
import pandas as pd
from datetime import datetime
import sys, os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from lib.sidebar import render_sidebar
from lib.icons import icon_title, icon_img
from lib.claude_client import grade_scrap
from lib.mock_data import SCRAP_DF

st.set_page_config(page_title="Log Scrap — ScrapSync", page_icon="images/logo_S.png", layout="centered")
render_sidebar()
st.image("images/banner.png", use_container_width=True)

st.markdown(icon_title("icon_factory", "Log Scrap"), unsafe_allow_html=True)
st.caption("Record scrap material from the production floor")

if "logged_scraps" not in st.session_state:
    st.session_state.logged_scraps = []

if "step" not in st.session_state:
    st.session_state.step = 1

# ── Progress bar ───────────────────────────────────────────────────────────────
steps = ["Material Info", "Photo", "Quantity & Stage"]
progress = (st.session_state.step - 1) / (len(steps) - 1) if len(steps) > 1 else 1.0
st.progress(progress)
cols = st.columns(len(steps))
for i, (col, label) in enumerate(zip(cols, steps), start=1):
    with col:
        if i < st.session_state.step:
            st.markdown(f'{icon_img("icon_check", 16)} **{label}**', unsafe_allow_html=True)
        elif i == st.session_state.step:
            st.markdown(f"**→ {label}**")
        else:
            st.markdown(f"{label}")

st.divider()

# ── Step 1 ─────────────────────────────────────────────────────────────────────
if st.session_state.step == 1:
    st.subheader("Step 1 — Material Info")
    with st.form("step1"):
        material_type = st.selectbox("Material Type *", ["Leather", "Synthetic", "Rubber", "Fabric"])
        col1, col2 = st.columns(2)
        with col1:
            material_code = st.text_input("Material Code *", placeholder="MAT-001")
        with col2:
            order_number = st.text_input("Order Number *", placeholder="ORD-2024-001")
        color = st.selectbox("Color *", ["Black", "Brown", "Tan", "White", "Navy", "Red", "Other"])
        submitted = st.form_submit_button("Next →", use_container_width=True, type="primary")

    if submitted:
        if not material_code or not order_number:
            st.error("Material Code and Order Number are required.")
        else:
            st.session_state.form = {
                "material_type": material_type,
                "material_code": material_code,
                "order_number": order_number,
                "color": color,
            }
            st.session_state.step = 2
            st.rerun()

# ── Step 2 ─────────────────────────────────────────────────────────────────────
elif st.session_state.step == 2:
    st.subheader("Step 2 — Photo")
    photo = st.file_uploader("Upload a photo of the scrap *", type=["jpg", "jpeg", "png"])
    if photo:
        st.image(photo, caption="Preview", use_container_width=True)
        st.session_state.form["photo"] = photo.name
    else:
        st.session_state.form["photo"] = None

    col1, col2 = st.columns(2)
    with col1:
        if st.button("← Back", use_container_width=True):
            st.session_state.step = 1
            st.rerun()
    with col2:
        if st.button("Next →", use_container_width=True, type="primary"):
            st.session_state.step = 3
            st.rerun()

# ── Step 3 ─────────────────────────────────────────────────────────────────────
elif st.session_state.step == 3:
    st.subheader("Step 3 — Quantity & Production Stage")
    with st.form("step3"):
        col1, col2 = st.columns(2)
        with col1:
            quantity_kg = st.number_input("Quantity (kg) *", min_value=0.1, max_value=5000.0, value=10.0, step=0.5)
        with col2:
            size_category = st.selectbox("Piece Size *", ["Small (<10cm)", "Medium (10–30cm)", "Large (>30cm)"])
        stage = st.selectbox("Production Stage *", ["Cutting", "Stitching", "Finishing"])
        tags = st.multiselect("Tags (optional)", ["reusable", "high-quality", "bulk", "urgent", "certified"])

        from lib.icons import svg_b64 as _svg_b64
        _sparkle_w = _svg_b64("icon_sparkle_white")
        st.markdown(f"""
        <style>
        div[data-testid="stForm"] button[kind="primaryFormSubmit"] {{
            background-image: url("{_sparkle_w}");
            background-repeat: no-repeat;
            background-size: 18px 18px;
            background-position: calc(50% + 102px) center;
        }}
        </style>
        """, unsafe_allow_html=True)
        submitted = st.form_submit_button("Submit & Grade with AI", use_container_width=True, type="primary")

    if submitted:
        form = st.session_state.form
        with st.spinner("Grading scrap with AI..."):
            result = grade_scrap(
                form["material_type"], form["color"], size_category, quantity_kg, stage
            )
        # Persist result and logged record in session_state so they survive reruns
        st.session_state.last_grade_result = result
        st.session_state.last_grade_qty    = quantity_kg
        record = {
            "id": f"SCR-{1100 + len(st.session_state.logged_scraps)}",
            "company": "My Company",
            "material_type": form["material_type"],
            "material_code": form["material_code"],
            "order_number": form["order_number"],
            "color": form["color"],
            "size_category": size_category,
            "quantity_kg": quantity_kg,
            "status": "available",
            "production_stage": stage,
            "ai_grade": result["grade"],
            "ai_predicted_reuse": result["best_use"],
            "tags": tags,
            "created_at": datetime.now().strftime("%Y-%m-%d"),
            "photo_url": form.get("photo"),
        }
        st.session_state.logged_scraps.append(record)
        st.rerun()

# Show result card whenever we're on step 3 and have a saved result
if st.session_state.step == 3 and "last_grade_result" in st.session_state:
    result     = st.session_state.last_grade_result
    quantity_kg = st.session_state.last_grade_qty
    grade_color = {"A": "🟢", "B": "🟡", "C": "🔴"}.get(result["grade"], "⚪")

    st.success("Scrap logged successfully!")
    st.divider()
    st.subheader("AI Grading Result")
    col1, col2, col3 = st.columns(3)
    col1.metric("Grade", f"{grade_color} {result['grade']}")
    col2.metric("Quantity", f"{quantity_kg} kg")
    col3.metric("Best Use", result["best_use"])
    st.info(f"**AI Analysis:** {result['reason']}")

    if st.button("Log Another Scrap", use_container_width=True):
        st.session_state.step = 1
        st.session_state.form = {}
        st.session_state.pop("last_grade_result", None)
        st.session_state.pop("last_grade_qty", None)
        st.rerun()

    if st.button("← Back"):
        st.session_state.step = 2
        st.rerun()

# ── Recent logs ────────────────────────────────────────────────────────────────
if st.session_state.logged_scraps:
    st.divider()
    st.subheader("Logged This Session")
    df = pd.DataFrame(st.session_state.logged_scraps)[
        ["id", "material_type", "quantity_kg", "ai_grade", "status", "created_at"]
    ]
    st.dataframe(df, use_container_width=True, hide_index=True)
