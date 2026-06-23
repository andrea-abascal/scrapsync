import streamlit as st

st.set_page_config(
    page_title="ScrapSync",
    page_icon="♻️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Role selector ──────────────────────────────────────────────────────────────
ROLES = {
    "Manufacturing Worker": {
        "icon": "🏭",
        "desc": "Log scrap from the production floor",
        "pages": ["Log Scrap"],
    },
    "Inventory Manager": {
        "icon": "📊",
        "desc": "Monitor inventory, tags and waste trends",
        "pages": ["Dashboard", "Sustainability", "Predict"],
    },
    "Industrial Buyer": {
        "icon": "🛒",
        "desc": "Browse and purchase available scrap",
        "pages": ["Marketplace", "Alerts", "Sales Leads"],
    },
}

if "role" not in st.session_state:
    st.session_state.role = None

# ── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.image("https://img.icons8.com/ios/100/2E7D32/recycle-sign.png", width=60)
    st.title("ScrapSync")
    st.caption("Circular economy for leather manufacturing")
    st.divider()

    st.subheader("Select your role")
    for role, meta in ROLES.items():
        if st.button(f"{meta['icon']} {role}", use_container_width=True,
                     type="primary" if st.session_state.role == role else "secondary"):
            st.session_state.role = role
            st.rerun()

    if st.session_state.role:
        st.divider()
        st.caption(f"Logged in as **{st.session_state.role}**")

# ── Main area ─────────────────────────────────────────────────────────────────
if not st.session_state.role:
    st.markdown("## Welcome to **ScrapSync** ♻️")
    st.markdown(
        "A B2B platform that transforms industrial leather waste from a disposal cost "
        "into a revenue stream by digitally orchestrating the regional ecosystem."
    )
    st.divider()

    col1, col2, col3 = st.columns(3)
    with col1:
        st.info("**01 — Frictionless Inventory**\n\nVirtualize scrap stocks using existing data formats without heavy infrastructure costs.")
    with col2:
        st.success("**02 — AI-Powered Intelligence**\n\nAuto-grade waste and predict availability to streamline buyer matching.")
    with col3:
        st.warning("**03 — Circular Marketplace**\n\nAggregate fragmented waste supplies to connect with local buyers.")

    st.divider()
    st.markdown("**← Select your role in the sidebar to get started.**")
else:
    role = st.session_state.role
    meta = ROLES[role]
    st.markdown(f"## {meta['icon']} {role}")
    st.caption(meta["desc"])
    st.divider()
    st.markdown(
        f"Use the **sidebar pages** to navigate your tools, "
        f"or click one of the links below:"
    )
    for page in meta["pages"]:
        st.markdown(f"- **{page}**")
    st.info("Navigate using the pages in the left sidebar.")
