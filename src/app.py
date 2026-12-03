import streamlit as st

import config
from services.interview import get_interview_questions
from ui.form import render_form
from ui.questions import render_questions

st.title("Interview Preparation App")
st.caption("Prepare yourself to questions based on your role")

if not config.OPENROUTER_API_KEY:
  st.error("Missing OPENROUTER_API_KEY. Store it in your .env file")
  st.stop()

job_details = render_form()
if job_details:
  job_title, seniority = job_details
  with st.spinner("Generating questions ... "):
    try:
      questions = get_interview_questions(job_title, seniority)
    except Exception as error:
      st.error(f"Could not generate questions: {error}")
      st.stop()
  render_questions(questions)
