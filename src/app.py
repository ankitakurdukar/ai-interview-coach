import streamlit as st
import config
import ui.interview_questions_generator as interview_questions_generator

st.set_page_config(page_title="Interview Prep", page_icon="🎯", layout="centered")

if not config.OPENROUTER_API_KEY:
  st.error("Missing OPENROUTER_API_KEY. Store it in your .env file")
  st.stop()

if "selected_function" not in st.session_state:
  st.session_state.selected_function = None

if not st.session_state.selected_function :
  st.title("Interview Buddy 🎯")
  st.caption("Practise for your next interview with questions tailored to your role.")
  col1, col2 = st.columns(2)
  with col1.container(border=True):
    st.subheader("Interview questions", divider=True)
    st.write("Get role-specific questions with answers, explanations and examples.")
    if st.button("Start", key="start_questions", type="primary", use_container_width=True):
      st.session_state.selected_function = "interview_questions"
      st.rerun()

  with col2.container(border=True):
    st.subheader("Job Description Analyzer", divider=True)
    st.caption("Coming soon")

if st.session_state.selected_function == "interview_questions":
  if st.button("← Back to start", key="go_to_main_menu", type="tertiary"):
    st.session_state.selected_function = None
    st.rerun()
  interview_questions_generator.render_question_generator()
