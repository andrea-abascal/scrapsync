import streamlit as st
import pandas as pd
import sys, os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from lib.mock_data import SCRAP_DF

st.set_page_config(page_title="Marketplace — ScrapSync", page_icon="🛒", layout="wide")

st.title("🛒 Scrap Marketplace")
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

# ── Summary bar ────────────────────────────────────────────────────────────────
col1, col2, col3 = st.columns(3)
col1.metric("Listings Available", len(filtered))
col2.metric("Total kg Available", f"{filtered['quantity_kg'].sum():.0f}")
col3.metric("Suppliers", filtered["company"].nunique())

st.divider()

if filtered.empty:
    st.warning("No listings match your filters. Try adjusting the sidebar.")
else:
    # ── Card grid (3 columns) ──────────────────────────────────────────────────
    cols = st.columns(3)
    for i, (_, row) in enumerate(filtered.iterrows()):
        with cols[i % 3]:
            grade_badge = {"A": "🟢 Grade A", "B": "🟡 Grade B", "C": "🔴 Grade C"}.get(row["ai_grade"], "⚪")
            with st.container(border=True):
                # Placeholder image (colour coded by material)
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
                st.caption(f"{grade_badge} · {row['production_stage']}")
                st.markdown(f"**{row['quantity_kg']} kg** · {row['size_category']}")
                st.caption(f"📍 {row.get('city', row.get('company', 'Unknown'))}")
                st.caption(f"Best use: {row['ai_predicted_reuse']}")

                if st.button("Express Interest", key=f"interest_{row['id']}", use_container_width=True):
                    st.success(f"Interest logged for {row['id']}. Seller will be notified.")

st.divider()
st.subheader("All Available Listings")
display_cols = ["id", "company", "material_type", "color", "quantity_kg",
                "ai_grade", "ai_predicted_reuse", "production_stage", "created_at"]
st.dataframe(filtered[display_cols], use_container_width=True, hide_index=True)
