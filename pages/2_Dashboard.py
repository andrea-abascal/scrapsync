import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import sys, os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from lib.sidebar import render_sidebar
from lib.icons import icon_title, icon_img
from lib.mock_data import SCRAP_DF

st.set_page_config(page_title="Dashboard — ScrapSync", page_icon="images/logo_S.png", layout="wide")
render_sidebar()
st.image("images/banner.png", use_container_width=True)

st.markdown(icon_title("icon_chart", "Inventory Dashboard"), unsafe_allow_html=True)
st.caption("Monitor scrap inventory across all production stages")

df = SCRAP_DF.copy()

# Include session scraps if any
if "logged_scraps" in st.session_state and st.session_state.logged_scraps:
    new_df = pd.DataFrame(st.session_state.logged_scraps)
    df = pd.concat([df, new_df], ignore_index=True)

# ── KPI Cards ──────────────────────────────────────────────────────────────────
total     = len(df)
avail_kg  = df[df['status']=='available']['quantity_kg'].sum()
sold_kg   = df[df['status']=='sold']['quantity_kg'].sum()
disc_kg   = df[df['status']=='discarded']['quantity_kg'].sum()

st.markdown(f"""
<style>
.kpi-grid {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 16px;
    margin: 8px 0 24px 0;
}}
.kpi-card {{
    background: #ffffff;
    border-radius: 12px;
    padding: 20px 24px 18px 24px;
    box-shadow: 0 2px 12px rgba(0,0,0,0.07);
    border-left: 5px solid #1A237E;
}}
.kpi-label {{
    font-size: 13px;
    font-weight: 700;
    color: #6B7280;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    margin-bottom: 8px;
}}
.kpi-value {{
    font-size: 34px;
    font-weight: 800;
    color: #1A237E;
    line-height: 1.1;
}}
</style>
<div class="kpi-grid">
    <div class="kpi-card" style="border-color:#1A237E;">
        <div class="kpi-label">Total Records</div>
        <div class="kpi-value">{total}</div>
    </div>
    <div class="kpi-card" style="border-color:#22C55E;">
        <div class="kpi-label">Available (kg)</div>
        <div class="kpi-value">{avail_kg:.0f}</div>
    </div>
    <div class="kpi-card" style="border-color:#3B82F6;">
        <div class="kpi-label">Sold (kg)</div>
        <div class="kpi-value">{sold_kg:.0f}</div>
    </div>
    <div class="kpi-card" style="border-color:#EF5350;">
        <div class="kpi-label">Discarded (kg)</div>
        <div class="kpi-value">{disc_kg:.0f}</div>
    </div>
</div>
""", unsafe_allow_html=True)

st.divider()

# ── Charts row 1 ───────────────────────────────────────────────────────────────
col1, col2 = st.columns(2)

with col1:
    st.subheader("Scrap by Material Type")
    mat_data = df.groupby("material_type")["quantity_kg"].sum().reset_index()
    fig = px.bar(mat_data, x="material_type", y="quantity_kg",
                 color="material_type", color_discrete_sequence=px.colors.qualitative.Set2,
                 labels={"quantity_kg": "kg", "material_type": "Material"})
    fig.update_layout(showlegend=False, height=300)
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.subheader("Status Breakdown")
    status_data = df.groupby("status")["quantity_kg"].sum().reset_index()
    fig2 = px.pie(status_data, names="status", values="quantity_kg",
                  color_discrete_sequence=["#2E7D32", "#FFA726", "#1A237E", "#EF5350"])
    fig2.update_layout(height=300)
    st.plotly_chart(fig2, use_container_width=True)

# ── Charts row 2 ───────────────────────────────────────────────────────────────
col3, col4 = st.columns(2)

with col3:
    st.subheader("Production Stage Distribution")
    stage_data = df.groupby("production_stage")["quantity_kg"].sum().reset_index()
    fig3 = px.funnel(stage_data, x="quantity_kg", y="production_stage",
                     color_discrete_sequence=["#2E7D32"])
    fig3.update_layout(height=300)
    st.plotly_chart(fig3, use_container_width=True)

with col4:
    st.subheader("AI Grade Distribution")
    grade_data = df.groupby("ai_grade")["quantity_kg"].sum().reset_index()
    color_map = {"A": "#2E7D32", "B": "#FFA726", "C": "#EF5350"}
    fig4 = px.bar(grade_data, x="ai_grade", y="quantity_kg",
                  color="ai_grade", color_discrete_map=color_map,
                  labels={"quantity_kg": "kg", "ai_grade": "Grade"})
    fig4.update_layout(showlegend=False, height=300)
    st.plotly_chart(fig4, use_container_width=True)

st.divider()

# ── Records table with filters ─────────────────────────────────────────────────
st.subheader("All Records")

fcol1, fcol2, fcol3 = st.columns(3)
with fcol1:
    filter_material = st.multiselect("Filter by Material", df["material_type"].unique())
with fcol2:
    filter_status = st.multiselect("Filter by Status", df["status"].unique())
with fcol3:
    filter_grade = st.multiselect("Filter by Grade", ["A", "B", "C"])

filtered = df.copy()
if filter_material:
    filtered = filtered[filtered["material_type"].isin(filter_material)]
if filter_status:
    filtered = filtered[filtered["status"].isin(filter_status)]
if filter_grade:
    filtered = filtered[filtered["ai_grade"].isin(filter_grade)]

display_cols = ["id", "company", "material_type", "color", "quantity_kg",
                "ai_grade", "status", "production_stage", "created_at"]
st.dataframe(
    filtered[display_cols].sort_values("created_at", ascending=False),
    use_container_width=True,
    hide_index=True,
)
st.caption(f"Showing {len(filtered)} of {len(df)} records")
