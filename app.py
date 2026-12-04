"""Serve RetailPulse with its startup appearance applied before React loads."""

from pathlib import Path
from runpy import run_path

import streamlit as st
from starlette.middleware import Middleware
from streamlit.runtime.scriptrunner import get_script_run_ctx

from src.startup import StartupAppearanceMiddleware


DASHBOARD_PATH = Path(__file__).resolve().with_name("dashboard.py")
app = st.App(DASHBOARD_PATH, middleware=[Middleware(StartupAppearanceMiddleware)])

if get_script_run_ctx(suppress_warning=True) is not None:
    # Direct script runners, including AppTest, still render the dashboard.
    run_path(str(DASHBOARD_PATH), run_name="__main__")
elif __name__ == "__main__":
    app.run()
