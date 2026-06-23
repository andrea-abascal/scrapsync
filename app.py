import streamlit as st
import base64
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from lib.icons import icon_img, icon_title, svg_b64

def get_base64(path):
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode()

st.set_page_config(
    page_title="ScrapSync",
    page_icon="images/logo_S.png",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Role selector ──────────────────────────────────────────────────────────────
ROLES = {
    "Manufacturing Worker": {
        "svg_icon": "icon_factory",
        "desc": "Log scrap from the production floor",
        "pages": {
            "Log Scrap": "pages/1_Log_Scrap.py",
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

if "role" not in st.session_state:
    st.session_state.role = None
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False
if "pending_role" not in st.session_state:
    st.session_state.pending_role = None

# ── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    # Hide Streamlit's default page nav, show only role-relevant links
    st.markdown("""
    <style>
    [data-testid="stSidebarNav"] { display: none; }

    [data-testid="stSidebarContent"] a[data-testid="stPageLink"] {
        display: block;
        background-color: #1A237E18;
        border-radius: 8px;
        padding: 10px 16px;
        margin-bottom: 6px;
        color: #1A237E !important;
        font-weight: 500;
        text-decoration: none;
        transition: background-color 0.2s;
    }
    [data-testid="stSidebarContent"] a[data-testid="stPageLink"]:hover {
        background-color: #1A237E33;
    }
    [data-testid="stSidebarContent"] a[data-testid="stPageLink-active"] {
        background-color: #1A237E !important;
        color: white !important;
        font-weight: 700;
    }
    </style>
    """, unsafe_allow_html=True)

    logo_b64 = get_base64("images/logo_name.png")
    st.markdown(f"""
        <a href="/" target="_self" style="display:block;">
            <img src="data:image/png;base64,{logo_b64}"
                 style="width:100%; cursor:pointer;">
        </a>
    """, unsafe_allow_html=True)
    st.markdown("*Circular economy for leather manufacturing*")
    st.divider()

    st.subheader("Select your role")
    for role, meta in ROLES.items():
        is_active = st.session_state.role == role
        filt = ("brightness(0) invert(1)" if is_active else
                "brightness(0) saturate(100%) invert(13%) sepia(53%) "
                "saturate(3000%) hue-rotate(218deg) brightness(80%)")
        col_icon, col_btn = st.columns([1, 5])
        with col_icon:
            st.markdown(
                f'<div style="display:flex;align-items:center;justify-content:center;height:40px;">'
                f'<img src="{svg_b64(meta["svg_icon"])}" width="22" height="22" '
                f'style="filter:{filt};">'
                f'</div>',
                unsafe_allow_html=True,
            )
        with col_btn:
            if st.button(role, use_container_width=True, key=f"role_{role}",
                         type="primary" if is_active else "secondary"):
                st.session_state.pending_role = role
                st.session_state.authenticated = False
                st.session_state.role = None
                st.rerun()

    # Show tools only when authenticated
    if st.session_state.role and st.session_state.authenticated:
        st.divider()
        st.caption(f"**{st.session_state.role}** tools:")
        for label, path in ROLES[st.session_state.role]["pages"].items():
            st.page_link(path, label=label)
    elif st.session_state.pending_role and not st.session_state.authenticated:
        st.divider()
        from lib.icons import icon_img
        st.markdown(f'{icon_img("icon_lock", 14)} Login to access tools', unsafe_allow_html=True)

# ── Banner — swap between "banner.png" and "banner_transparent.png" to test ───
st.image("images/banner.png", use_container_width=True)

# ── Main area ─────────────────────────────────────────────────────────────────
if st.session_state.pending_role and not st.session_state.authenticated:
    # ── Login form ─────────────────────────────────────────────────────────────
    role = st.session_state.pending_role
    meta = ROLES[role]
    st.markdown(icon_title({"Manufacturing Worker":"icon_factory","Inventory Manager":"icon_chart","Industrial Buyer":"icon_cart"}.get(role,"icon_factory"), role), unsafe_allow_html=True)
    st.caption(meta["desc"])
    st.divider()

    _, col, _ = st.columns([1, 2, 1])
    with col:
        st.markdown(f'### {icon_img("icon_lock", 20)} Login to continue', unsafe_allow_html=True)
        with st.form("login_form"):
            username = st.text_input("Username", placeholder="test_user")
            password = st.text_input("Password", type="password", placeholder="••••••••")
            submitted = st.form_submit_button("Login", use_container_width=True, type="primary")
            if submitted:
                if username == "test_user" and password == "test123":
                    st.session_state.role = role
                    st.session_state.authenticated = True
                    st.session_state.pending_role = None
                    st.rerun()
                else:
                    st.error("❌ Invalid credentials. Try: test_user / test123")

elif not st.session_state.role:
    img_b64 = get_base64("images/scraps_image.jpg")

    st.image("images/logo_name.png", width=220)
    st.markdown(
        "<p style='font-size:18px; color:#1A237E; margin-top:0;'>"
        "Digitally connecting leather manufacturers and buyers across Mexico's industrial regions to build a circular economy for production waste."
        "</p>",
        unsafe_allow_html=True,
    )
    st.divider()

    st.markdown(f"""
    <style>
    .cards-grid {{
        display: grid;
        grid-template-columns: 1fr 1fr 1fr;
        gap: 28px;
        margin: 8px 0 32px 0;
    }}
    .cards-wrapper {{
        border-radius: 20px;
        overflow: hidden;
        padding: 40px 36px;
        background-image: linear-gradient(rgba(255,255,255,0.30), rgba(255,255,255,0.30)),
                          url("data:image/jpg;base64,{img_b64}");
        background-size: cover;
        background-position: center;
    }}
    .card {{
        background: rgba(255,255,255,0.92);
        border-radius: 16px;
        padding: 36px 30px 32px 30px;
        box-shadow: 0 4px 20px rgba(0,0,0,0.10);
        border-top: 5px solid;
        display: flex;
        flex-direction: column;
        gap: 14px;
        transition: box-shadow 0.2s;
    }}
    .card:hover {{ box-shadow: 0 8px 32px rgba(0,0,0,0.18); }}
    .card-blue   {{ border-color: #3B82F6; }}
    .card-green  {{ border-color: #22C55E; }}
    .card-amber  {{ border-color: #F59E0B; }}
    .card-icon {{ font-size: 32px; line-height: 1; }}
    .card-title {{
        font-size: 17px;
        font-weight: 700;
        color: #1A237E;
        letter-spacing: 0.01em;
        line-height: 1.3;
    }}
    .card-divider {{
        width: 36px;
        height: 3px;
        border-radius: 2px;
        margin: 2px 0;
    }}
    .card-blue  .card-divider {{ background: #3B82F6; }}
    .card-green .card-divider {{ background: #22C55E; }}
    .card-amber .card-divider {{ background: #F59E0B; }}
    .card-body {{
        font-size: 15px;
        color: #4B5563;
        line-height: 1.75;
    }}
    </style>

    <div class="cards-wrapper">
        <div class="cards-grid">
            <div class="card card-blue">
                <div class="card-title">Frictionless Inventory</div>
                <div class="card-divider"></div>
                <div class="card-body">Virtualize scrap stocks using existing data formats without heavy infrastructure costs.</div>
            </div>
            <div class="card card-green">
                <div class="card-title">AI-Powered Intelligence</div>
                <div class="card-divider"></div>
                <div class="card-body">Auto-grade waste and predict availability to streamline buyer matching.</div>
            </div>
            <div class="card card-amber">
                <div class="card-title">Circular Marketplace</div>
                <div class="card-divider"></div>
                <div class="card-body">Aggregate fragmented waste supplies to connect with local buyers.</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()
    st.markdown("**← Select your role in the sidebar to get started.**")

else:
    role = st.session_state.role
    meta = ROLES[role]
    st.markdown(icon_title({"Manufacturing Worker":"icon_factory","Inventory Manager":"icon_chart","Industrial Buyer":"icon_cart"}.get(role,"icon_factory"), role), unsafe_allow_html=True)
    st.caption(meta["desc"])
    st.divider()
    st.markdown("Use the **sidebar pages** to navigate your tools, or click one of the links below:")
    for page in meta["pages"].keys():
        st.markdown(f"- **{page}**")
    st.info("Navigate using the pages in the left sidebar.")
