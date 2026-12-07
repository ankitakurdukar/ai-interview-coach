import streamlit as st
import config
import ui.interview_questions_generator as interview_questions_generator
from ui.theme import hero

st.set_page_config(page_title="Interview Prep", page_icon="🎯", layout="centered")

if not config.OPENROUTER_API_KEY:
  st.error("Missing OPENROUTER_API_KEY. Store it in your .env file")
  st.stop()

if "selected_function" not in st.session_state:
  st.session_state.selected_function = None

if not st.session_state.selected_function :
  hero(
    "AI Interview Coach",
    "Practise for your next interview with questions tailored to your role and level.",
    chips=["Role-specific", "Seniority-aware", "Practise both sides of the table"],
  )

  st.write("")
  col1, col2 = st.columns(2)
  with col1.container(border=True, height="stretch"):
    st.markdown("#### :material/quiz: Interview questions")
    st.write("Practise answers with explanations and examples, or get smart questions to ask the interviewer.")
    if st.button("Start practising", key="start_questions", type="primary", icon=":material/arrow_forward:",
                 use_container_width=True):
      st.session_state.selected_function = "interview_questions"
      st.rerun()

  with col2.container(border=True, height="stretch"):
    st.markdown("#### :material/description: Job description analyzer")
    st.write("Compare your CV with a job description and see where you fit and what to prepare.")
    st.badge("Coming soon", icon=":material/schedule:", color="gray")

  st.write("")
  st.markdown("#### How it works")
  step1, step2, step3 = st.columns(3)
  step1.markdown(":material/badge: **1. Your role**  \nEnter the job title and your seniority.")
  step2.markdown(":material/auto_awesome: **2. Generate**  \nGet five tailored questions in seconds.")
  step3.markdown(":material/school: **3. Practise**  \nTry answering first, then open the sample answer.")

if st.session_state.selected_function == "interview_questions":
  if st.button("Back to start", key="go_to_main_menu", type="tertiary", icon=":material/arrow_back:"):
    st.session_state.selected_function = None
    st.rerun()
  interview_questions_generator.render_question_generator()
