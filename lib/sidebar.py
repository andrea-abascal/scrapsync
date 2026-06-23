import streamlit as st
import base64
import os
from lib.icons import icon_img, svg_b64

ROLES = {
    "Manufacturing Worker": {
        "svg_icon": "icon_factory",
        "desc": "Log scrap from the production floor",
        "pages": {
            "Log Scrap":    "pages/1_Log_Scrap.py",
        },
    },
    "Inventory Manager": {
        "svg_icon": "icon_chart",
        "desc": "Monitor inventory, tags and waste trends",
        "pages": {
            "Dashboard":      "pages/2_Dashboard.py",
            "Sustainability": "pages/3_Sustainability.py",
            "Predict":        "pages/4_Predict.py",
        },
    },
    "Industrial Buyer": {
        "svg_icon": "icon_cart",
        "desc": "Browse and purchase available scrap",
        "pages": {
            "Marketplace": "pages/5_Marketplace.py",
            "Alerts":      "pages/6_Alerts.py",
            "Sales Leads": "pages/7_Sales_Leads.py",
        },
    },
}

def _get_base64(path):
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode()

def render_sidebar():
    root = os.path.dirname(os.path.dirname(__file__))
    logo_b64 = _get_base64(os.path.join(root, "images/logo_name.png"))

    with st.sidebar:
        st.markdown("""
        <style>
        [data-testid="stSidebarNav"] { display: none; }

        [data-testid="stSidebarContent"] a[data-testid="stPageLink-NavLink"] {
            display: block;
            background-color: #1A237E22;
            border-radius: 8px;
            padding: 10px 16px;
            margin-bottom: 6px;
            color: #1A237E !important;
            font-weight: 600 !important;
            text-decoration: none;
            transition: background-color 0.2s;
        }
        [data-testid="stSidebarContent"] a[data-testid="stPageLink-NavLink"]:hover {
            background-color: #1A237E44;
        }
        [data-testid="stSidebarContent"] a[data-testid="stPageLink-NavLink"][aria-current="page"] {
            background-color: #1A237E !important;
            color: white !important;
        }
        </style>
        """, unsafe_allow_html=True)

        # Clickable logo → home
        st.markdown(f"""
            <a href="/" target="_self" style="display:block;">
                <img src="data:image/png;base64,{logo_b64}"
                     style="width:100%; cursor:pointer;">
            </a>
        """, unsafe_allow_html=True)
        st.markdown("*Circular economy for leather manufacturing*")
        st.divider()

        # Role selector — icon + button in columns
        st.subheader("Select your role")
        for role, meta in ROLES.items():
            col_icon, col_btn = st.columns([1, 5])
            with col_icon:
                st.markdown(
                    f'<div style="display:flex;align-items:center;height:38px;">'
                    f'{icon_img(meta["svg_icon"], 28)}</div>',
                    unsafe_allow_html=True
                )
            with col_btn:
                if st.button(role, use_container_width=True,
                             type="primary" if st.session_state.get("role") == role else "secondary",
                             key=f"sidebar_role_{role}"):
                    st.session_state.pending_role = role
                    st.session_state.role = None
                    st.session_state.authenticated = False
                    st.switch_page("app.py")

        # Role-specific page links — only when authenticated
        current_role = st.session_state.get("role")
        authenticated = st.session_state.get("authenticated", False)
        if current_role and authenticated and current_role in ROLES:
            st.divider()
            st.caption(f"**{current_role}** tools:")
            for label, path in ROLES[current_role]["pages"].items():
                st.page_link(path, label=label)
        elif st.session_state.get("pending_role") and not authenticated:
            st.divider()
            st.markdown(
                f'{icon_img("icon_lock", 14)} Login to access tools',
                unsafe_allow_html=True
            )
