
import streamlit as st
import config
import textwrap

# ==========================================
# Theme Management
# ==========================================

def initialize_theme():
    """
    Initialize the application theme.

    Uses the default theme if no theme has been selected.
    """

    if "app_theme" not in st.session_state:

        st.session_state.app_theme = config.DEFAULT_THEME


def apply_theme_styles():
    """
    Apply global CSS styles based on the active theme.
    """

    theme_name = st.session_state.app_theme
    theme = config.THEMES[theme_name]

    st.markdown(
        f"""
        <style>

        /* ==================================
           Global Application Styles
        ================================== */

        .stApp {{
            background-color: {theme["background"]};
            color: {theme["text"]};
        }}

        [data-testid="stHeader"] {{
            background-color: {theme["background"]};
        }}

        [data-testid="stSidebar"] {{
            background-color: {theme["sidebar"]};
            border-right: 1px solid {theme["border"]};
        }}

        [data-testid="stSidebar"] * {{
            color: {theme["text"]};
        }}
        
        /* ==================================
           Main Content
        ================================== */

        .block-container {{
            padding-top: 2rem;
            padding-bottom: 2rem;
        }}

        h1, h2, h3, h4 {{
            color: {theme["text"]};
        }}

        p, label, .stCaption {{
            color: {theme["muted"]};
        }}

        hr {{
            border-color: {theme["border"]};
        }}

        /* ==================================
           Metric Cards
        ================================== */

        [data-testid="stMetric"] {{
            background-color: {theme["surface"]};
            border: 1px solid {theme["border"]};
            border-radius: 10px;
            padding: 15px;
        }}
       

        /* ==================================
           Input Elements
        ================================== */

        .stTextInput input,
        .stSelectbox div[data-baseweb="select"] > div {{
            background-color: {theme["input_background"]};
            color: {theme["text"]};
            border-color: {theme["border"]};
        }}

        /* ==================================
           Buttons
        ================================== */

        .stButton > button {{
            border-radius: 8px;
            border-color: {theme["border"]};
        }}
              

        /* ==================================
           Custom Application Header
        ================================== */

        .mrt-header {{
            background-color: {theme["surface"]};
            border: 1px solid {theme["border"]};
            border-left: 5px solid {theme["primary"]};
            border-radius: 12px;
            padding: 22px 26px;
            margin-bottom: 18px;
        }}

        .mrt-header-title {{
            color: {theme["primary"]};
            font-size: 27px;
            font-weight: 700;
            margin: 0;
        }}

        .mrt-header-description {{
            color: {theme["muted"]};
            font-size: 14px;
            margin-top: 7px;
            margin-bottom: 0;
        }}

        .mrt-header-icon {{
            font-size: 34px;
        }}

        </style>
        """,
        unsafe_allow_html=True
    )


# ==========================================
# Application Header
# ==========================================

# def render_header():
#     """
#     Display the main application header.
#     """
#
#     initialize_theme()
#     apply_theme_styles()
#
#     st.markdown(
#         f"""
#         <div class="mrt-header">
#             <div class="mrt-header-icon">🔬</div>
#             <div class="mrt-header-title">
#                 {config.APP_TITLE}
#             </div>
#             <div class="mrt-header-description">
#                 {config.APP_DESCRIPTION}
#             </div>
#         </div>
#         """,
#         unsafe_allow_html=True
#     )


def render_header():
    """
    Display the main application header and theme switch.
    """

    initialize_theme()
    apply_theme_styles()

    col1, col2 = st.columns([0.89, 0.11])

    with col1:
        st.markdown(
            f"""
    <div class="mrt-header">
        <div class="mrt-header-icon">🔬</div>
        <div class="mrt-header-title">{config.APP_TITLE}</div>
        <div class="mrt-header-description">{config.APP_DESCRIPTION}</div>
    </div>
    """.strip(),
            unsafe_allow_html=True,
        )

        # header_html = textwrap.dedent(
        #     f"""
        #     <div class="mrt-header">
        #
        #         <div class="mrt-header-icon">🔬</div>
        #
        #         <div class="mrt-header-title">
        #             {config.APP_TITLE}
        #         </div>
        #
        #         <div class="mrt-header-description">
        #             {config.APP_DESCRIPTION}
        #         </div>
        #
        #     </div>
        #     """
        # )
        #
        # st.markdown(
        #     header_html,
        #     unsafe_allow_html=True
        # )

    with col2:

        current_theme = st.session_state.app_theme

        button_icon = "🌙" if current_theme == "light" else "☀️"

        button_help = (
            "Switch to Dark Mode"
            if current_theme == "light"
            else "Switch to Light Mode"
        )

        # if st.button(
        #     button_icon,
        #     key="theme_toggle_button",
        #     help=button_help,
        #     use_container_width=True
        # ):

        if st.button(
                button_icon,
                key="theme_toggle_button",
                help=button_help,
                use_container_width=False
        ):


            if current_theme == "light":
                st.session_state.app_theme = "dark"
            else:
                st.session_state.app_theme = "light"

            st.rerun()



# ==========================================
# Sidebar Navigation
# ==========================================


def render_sidebar():
    """
    Display the role-based sidebar navigation.
    Return the selected page ID.
    """

    role_labels = {
        config.EMPLOYER_ROLE: "کارفرما",
        config.OPERATOR_ROLE: "بهره‌بردار",
    }

    with st.sidebar:
        st.title("🔬 سامانه بازرسی MRT")
        st.caption("سامانه بازرسی و تحلیل سیم‌بکسل")
        st.divider()

        st.subheader("محیط آزمایشی")

        selected_role = st.selectbox(
            label="نقش کاربر",
            options=[config.EMPLOYER_ROLE, config.OPERATOR_ROLE],
            format_func=lambda role: role_labels[role],
            key="prototype_user_role",
        )

        st.divider()
        st.subheader("منوی اصلی")

        navigation_items = config.NAVIGATION_ITEMS[selected_role]

        navigation_key = f"navigation_page_{selected_role}"

        if navigation_key not in st.session_state:
            st.session_state[navigation_key] = list(navigation_items.keys())[0]

        selected_page = st.radio(
            label="صفحات",
            options=list(navigation_items.keys()),
            format_func=lambda page: (
                f"{config.NAVIGATION_ICONS[page]}  "
                f"{navigation_items[page]}"
            ),
            label_visibility="collapsed",
            key=navigation_key,
        )

        st.divider()
        st.caption("MRT Inspection Software")
        st.caption("Version 1.0.0")

    return selected_page


def navigate_to_dashboard(role):
    st.session_state[
        f"navigation_page_{role}"
    ] = "dashboard"