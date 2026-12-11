import streamlit as st

from ui.theme import hero

def render_home_page():
  """Start screen: what the app does and a button to start practicing."""
  hero(
    "AI Interview Coach",
    "Practice for your next interview with questions tailored to your role and level.",
    chips=["Role-specific", "Seniority-aware", "Practice both sides of the table"],
  )

  st.write("")
  col1, col2 = st.columns(2)
  with col1.container(border=True, height="stretch"):
    st.markdown("#### :material/quiz: Interview questions")
    st.write("Practice answers with explanations and examples, or get smart questions to ask the interviewer.")
    if st.button("Start practicing", key="start_questions", type="primary", icon=":material/arrow_forward:",
                 use_container_width=True):
      st.session_state.selected_function = "interview_questions"
      st.rerun()

  with col2.container(border=True, height="stretch"):
    st.markdown("#### :material/description: AI Mock Interview Simulation")
    st.write("An AI Interviewer asks one question at a time and you answer, then you get an evaluation at the end")
    if st.button("Start mock interview", key="start_mock_interview", type="primary", icon=":material/arrow_forward:",
                  use_container_width=True):       
      st.session_state.selected_function = "mock_interview"
      st.rerun()

  st.write("")
  st.markdown("#### How it works")
  step1, step2, step3 = st.columns(3)
  step1.markdown(":material/badge: **1. Your role**  \nEnter the job title and your seniority.")
  step2.markdown(":material/auto_awesome: **2. Generate**  \nGet five tailored questions in seconds.")
  step3.markdown(":material/school: **3. Practice**  \nTry answering first, then open the sample answer.")
