import streamlit as st
import config
import ui.interview_questions_generator as interview_questions_generator

if not config.OPENROUTER_API_KEY:
  st.error("Missing OPENROUTER_API_KEY. Store it in your .env file")
  st.stop()

st.title("Interview Preparation App")

if "selected_function" not in st.session_state:
  st.session_state.selected_function = None

if not st.session_state.selected_function :
  st.markdown("Select a function to prepare for your interview")
  if st.button("Generate Interview Questions"):
    st.session_state.selected_function = "interview_questions"
    st.rerun()

if st.session_state.selected_function == "interview_questions":
  if st.button("Go to Main Menu"):
    st.session_state.selected_function = None
    st.rerun()
  interview_questions_generator.render_question_generator()
