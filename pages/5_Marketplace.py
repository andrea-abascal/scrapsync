import streamlit as st
import pandas as pd
import sys, os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from lib.sidebar import render_sidebar
from lib.icons import icon_title, icon_img
from lib.mock_data import SCRAP_DF

st.set_page_config(page_title="Marketplace — ScrapSync", page_icon="images/logo_S.png", layout="wide")
render_sidebar()
st.image("images/banner.png", use_container_width=True)

st.markdown(icon_title("icon_cart", "Scrap Marketplace"), unsafe_allow_html=True)
st.caption("Browse available leather scrap from regional manufacturers")

df = SCRAP_DF[SCRAP_DF["status"] == "available"].copy()

# Include session scraps if any
if "logged_scraps" in st.session_state and st.session_state.logged_scraps:
    new_df = pd.DataFrame(st.session_state.logged_scraps)
    new_df = new_df[new_df["status"] == "available"]
    df = pd.concat([df, new_df], ignore_index=True)

# ── Sidebar filters ────────────────────────────────────────────────────────────
with st.sidebar:
    st.subheader("Filters")
    filter_material = st.multiselect("Material Type", df["material_type"].unique(),
                                     default=list(df["material_type"].unique()))
    filter_grade = st.multiselect("AI Grade", ["A", "B", "C"], default=["A", "B", "C"])
    min_qty, max_qty = st.slider("Quantity (kg)", 0.0, float(df["quantity_kg"].max()),
                                  (0.0, float(df["quantity_kg"].max())))
    filter_stage = st.multiselect("Production Stage", df["production_stage"].unique(),
                                   default=list(df["production_stage"].unique()))

filtered = df[
    df["material_type"].isin(filter_material) &
    df["ai_grade"].isin(filter_grade) &
    df["quantity_kg"].between(min_qty, max_qty) &
    df["production_stage"].isin(filter_stage)
].copy()

# ── KPI cards ─────────────────────────────────────────────────────────────────
st.markdown(f"""
<style>
.kpi-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; margin-bottom: 20px; }}
.kpi-card {{
    background: #ffffff;
    border-radius: 12px;
    padding: 20px 24px;
    box-shadow: 0 2px 12px rgba(0,0,0,0.07);
    border-left: 5px solid #1A237E;
}}
.kpi-label {{ font-size: 14px; font-weight: 700; color: #6B7280; text-transform: uppercase; letter-spacing: 0.05em; margin-bottom: 6px; }}
.kpi-value {{ font-size: 32px; font-weight: 800; color: #1A237E; }}
</style>
<div class="kpi-grid">
    <div class="kpi-card">
        <div class="kpi-label">Listings Available</div>
        <div class="kpi-value">{len(filtered)}</div>
    </div>
    <div class="kpi-card" style="border-color:#22C55E;">
        <div class="kpi-label">Total kg Available</div>
        <div class="kpi-value">{filtered['quantity_kg'].sum():.0f}</div>
    </div>
    <div class="kpi-card" style="border-color:#F59E0B;">
        <div class="kpi-label">Suppliers</div>
        <div class="kpi-value">{filtered['company'].nunique()}</div>
    </div>
</div>
""", unsafe_allow_html=True)

st.divider()

if "interests" not in st.session_state:
    st.session_state.interests = set()

if filtered.empty:
    st.warning("No listings match your filters. Try adjusting the sidebar.")
else:
    # ── Card grid (3 columns) ──────────────────────────────────────────────────
    cols = st.columns(3)
    for i, (_, row) in enumerate(filtered.iterrows()):
        with cols[i % 3]:
            grade_icon = {"A": icon_img("icon_grade_a", 16), "B": icon_img("icon_grade_b", 16), "C": icon_img("icon_grade_c", 16)}.get(row["ai_grade"], "")
            grade_badge = f'{grade_icon} Grade {row["ai_grade"]}'
            with st.container(border=True):
                material_color = {
                    "Leather": "#8B4513", "Synthetic": "#607D8B",
                    "Rubber": "#424242", "Fabric": "#7B68EE"
                }.get(row["material_type"], "#9E9E9E")

                st.markdown(
                    f'<div style="background:{material_color};height:80px;border-radius:8px;'
                    f'display:flex;align-items:center;justify-content:center;'
                    f'color:white;font-weight:bold;font-size:18px;">'
                    f'{row["material_type"]}</div>',
                    unsafe_allow_html=True,
                )
                st.markdown(f"**{row['material_type']} — {row['color']}**")
                st.markdown(f'{grade_badge} · {row["production_stage"]}', unsafe_allow_html=True)
                st.markdown(f"**{row['quantity_kg']} kg** · {row['size_category']}")
                st.markdown(f'{icon_img("icon_pin", 14)} {row.get("city", row.get("company", "Unknown"))}', unsafe_allow_html=True)
                st.caption(f"Best use: {row['ai_predicted_reuse']}")

                is_interested = row["id"] in st.session_state.interests
                btn_label = "Interest Expressed — Remove" if is_interested else "Express Interest"
                btn_type  = "secondary" if is_interested else "primary"

                if st.button(btn_label, key=f"interest_{row['id']}",
                             use_container_width=True, type=btn_type):
                    if is_interested:
                        st.session_state.interests.discard(row["id"])
                    else:
                        st.session_state.interests.add(row["id"])
                    st.rerun()

st.divider()
st.subheader("All Available Listings")
display_cols = ["id", "company", "material_type", "color", "quantity_kg",
                "ai_grade", "ai_predicted_reuse", "production_stage", "created_at"]
st.dataframe(filtered[display_cols], use_container_width=True, hide_index=True)
