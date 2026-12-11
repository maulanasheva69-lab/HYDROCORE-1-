
import streamlit as st

from database import init_db, init_pumping_tables


# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="HYDROCORE | Hydrogeological System",
    page_icon="💧",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==========================================
# 2. DATABASE INITIALIZATION
# ==========================================

init_db()
init_pumping_tables()


# ==========================================
# 3. APPLICATION NAVIGATION
# ==========================================

pages = {
    "WORKSPACE": [

        st.Page(
            "pages/1_Dashboard.py",
            title="Dashboard",
            icon="📊",
            default=True
        ),

        st.Page(
            "pages/2_Database.py",
            title="Database",
            icon="🗃️"
        ),

        st.Page(
            "pages/3_Pumping_Test.py",
            title="Pumping Test",
            icon="📈"
        ),

        st.Page(
            "pages/4_Simulation.py",
            title="Simulation",
            icon="🌊"
        ),

        st.Page(
            "pages/5_Reports.py",
            title="Reports",
            icon="📑"
        )

    ]
}


# ==========================================
# 4. RUN NAVIGATION
# ==========================================

navigation = st.navigation(pages)

navigation.run()
