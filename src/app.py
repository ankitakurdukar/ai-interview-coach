import streamlit as st

import config
from services.interview import get_interview_questions
from ui.form import render_form
from ui.questions import render_questions
import prompts.openai as openAIPrompts

st.title("Interview Preparation App")
st.caption("Prepare yourself to questions based on your role")

if not config.OPENROUTER_API_KEY:
  st.error("Missing OPENROUTER_API_KEY. Store it in your .env file")
  st.stop()

# st.session_state survives reruns; plain variables are reset on every click.
if "questions" not in st.session_state:
  st.session_state.questions = []
  st.session_state.messages = []


def fetch_questions(messages):
  """Ask the model for questions. Saves the conversation and returns the new questions."""
  with st.spinner("Generating questions ... "):
    try:
      new_questions = get_interview_questions(messages)
    except Exception as error:
      st.error(f"Could not generate questions: {error}")
      st.stop()
  # Keep the model's answer in the history so it can avoid repeating itself.
  st.session_state.messages = openAIPrompts.add_assistant_reply(messages, new_questions)
  return new_questions


# 1. Submit: start a new conversation for this role.
job_details = render_form()
if job_details:
  job_title, seniority = job_details
  messages = openAIPrompts.generate_interview_questions_prompt(job_title, seniority)
  st.session_state.questions = fetch_questions(messages)

# 2. Always draw from session state, so questions survive button clicks.
if st.session_state.questions:
  render_questions(st.session_state.questions)

  # 3. Load more: continue the saved conversation and add the new questions.
  if st.button("Generate New Questions"):
    messages = openAIPrompts.generate_more_questions_prompt(st.session_state.messages)
    st.session_state.questions = st.session_state.questions + fetch_questions(messages)
    st.rerun()
