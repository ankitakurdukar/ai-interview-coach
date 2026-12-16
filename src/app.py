import streamlit as st
import config
from ui.home_page import render_home_page
from ui.questions_page import render_questions_page
from ui.mock_interview import render_mock_interview_page
from ui.theme import PAGE_CSS

st.set_page_config(page_title="AI Interview Coach", page_icon="🎯", layout="centered")
st.html(PAGE_CSS)

if not config.OPENROUTER_API_KEY:
  st.error("Missing OPENROUTER_API_KEY. Store it in your .env file")
  st.stop()

if "selected_function" not in st.session_state:
  st.session_state.selected_function = None

if not st.session_state.selected_function:
  render_home_page()

if st.session_state.selected_function == "interview_questions":
  if st.button("Back to start", key="go_to_main_menu", type="tertiary", icon=":material/arrow_back:"):
    st.session_state.selected_function = None
    st.rerun()
  render_questions_page()
elif st.session_state.selected_function == "mock_interview":
  if st.button("Back to start", key="go_to_main_menu", type="tertiary", icon=":material/arrow_back:"):
    st.session_state.selected_function = None
    st.rerun()
  render_mock_interview_page()
