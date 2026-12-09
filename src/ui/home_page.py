import streamlit as st

from ui.theme import hero

def render_home_page():
  """Start screen: what the app does and a button to start practising."""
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
