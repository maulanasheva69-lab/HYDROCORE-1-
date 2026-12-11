
import streamlit as st


def apply_sidebar_style():

    st.markdown("""
    <style>

    /* SIDEBAR BACKGROUND */
    section[data-testid="stSidebar"] {
        background: linear-gradient(
            180deg,
            #102A43 0%,
            #123B5A 100%
        );
        border-right: 1px solid #244B68;
    }

    /* SIDEBAR TEXT */
    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] span,
    section[data-testid="stSidebar"] label {
        color: #EAF4FA;
    }

    /* SIDEBAR NAVIGATION */
    section[data-testid="stSidebar"] [data-testid="stSidebarNav"] {
        padding: 12px 10px;
    }

    /* NAVIGATION LINKS */
    section[data-testid="stSidebar"] [data-testid="stSidebarNav"] a {
        border-radius: 10px;
        padding: 10px 14px;
        margin-bottom: 5px;
        transition: all 0.2s ease;
    }

    /* HOVER EFFECT */
    section[data-testid="stSidebar"] [data-testid="stSidebarNav"] a:hover {
        background-color: rgba(53, 197, 244, 0.15);
        color: #35C5F4 !important;
    }

    /* ACTIVE PAGE */
    section[data-testid="stSidebar"] [data-testid="stSidebarNav"] a[aria-current="page"] {
        background: linear-gradient(
            90deg,
            #176B87,
            #1597B5
        );
        border-left: 3px solid #54D6F2;
    }

    /* ACTIVE PAGE TEXT */
    section[data-testid="stSidebar"] [data-testid="stSidebarNav"] a[aria-current="page"] span {
        color: #FFFFFF !important;
        font-weight: 700;
    }

    </style>
    """, unsafe_allow_html=True)
