
import streamlit as st

import config

from ui.system_management import render_system_management

from ui.operator_management import render_operator_management

from ui.layout import initialize_theme, apply_theme_styles, render_sidebar
from ui.cableway_management import render_cableway_management

from ui.upload import render_upload_page

from ui.dashboard import render_dashboard
from ui.cableway_information import render_cableway_information
from ui.upload import render_upload_page
from ui.signal_view import render_signal_view
from ui.mfl_view import render_mfl_page
from ui.trend_view import render_trend_page
from ui.history_view import render_history_page
from ui.statistics_view import render_statistics_page
from ui.inspection_info import render_inspection_info_page
from database.connection import create_tables

def main():
    """
    Main application controller.

    Initializes the application, renders the shared layout,
    and displays the selected page.
    """

    # ==========================================
    # Application Configuration
    # ==========================================

    st.set_page_config(
        page_title="",
        page_icon=None,
        layout=config.APP_LAYOUT
    )

    create_tables()

    # ==========================================
    # Shared Interface Components
    # ==========================================

    if st.session_state.pop("return_to_operator_dashboard", False):
        st.session_state[
            f"navigation_page_{config.OPERATOR_ROLE}"
        ] = "dashboard"

    # selected_page = render_sidebar()
    # selected_role = st.session_state["prototype_user_role"]

    initialize_theme()
    apply_theme_styles()

    selected_page = render_sidebar()
    selected_role = st.session_state["prototype_user_role"]



    # ==========================================
    # Page Navigation
    # ==========================================

    selected_role = st.session_state["prototype_user_role"]

    if selected_page == "dashboard":
        render_dashboard(selected_role)


    elif selected_page == "operator_management":

        render_operator_management()


    elif selected_page == "cableway_management":
        render_cableway_management()


    elif selected_page == "system_management":
        render_system_management()


    elif selected_page == "cableway_information":
        render_cableway_information()

    elif selected_page == "inspection_upload":
        render_upload_page()


    elif selected_page == "signal_view":

        render_signal_view()


    elif selected_page == "statistics":

        render_statistics_page()


    else:

        st.warning("صفحه انتخاب‌شده در دسترس نیست.")


if __name__ == "__main__":
    main()
