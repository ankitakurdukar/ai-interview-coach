import streamlit as st

from services.interview import get_interview_questions, get_questions_to_interviewer
from ui.job_details_form import render_form
from ui.generated_questions import render_questions
import prompts.openai as openAIPrompts

def fetch_questions(messages):
  """Ask the model for questions. Saves the conversation and returns the new questions."""
  with st.spinner("Generating questions ... "):
    try:
      # Each mode has its own schema, so call the matching service.
      if st.session_state.type_of_request == "to_interviewer":
        new_questions = get_questions_to_interviewer(messages)
      else:
        new_questions = get_interview_questions(messages)
    except Exception as error:
      st.error(f"Could not generate questions: {error}")
      st.stop()

  # Keep the model's answer in the history so it can avoid repeating itself.
  if st.session_state.type_of_request == "to_interviewer":
    st.session_state.messages = openAIPrompts.add_assistant_reply_to_interviewer(messages, new_questions)
  else:
    st.session_state.messages = openAIPrompts.add_assistant_reply_to_candidate(messages, new_questions)

  return new_questions


def render_question_generator():
  # st.session_state survives reruns; plain variables are reset on every click.
  if "questions" not in st.session_state:
    st.session_state.questions = []
    st.session_state.messages = []
    st.session_state.type_of_request = "to_candidate"

  # 1. Submit: start a new conversation for this role.
  job_details = render_form()
  if job_details:
    type_of_request, job_title, seniority = job_details
    # Keep the role in session state so the caption survives reruns.
    st.session_state.job_title = job_title
    st.session_state.seniority = seniority
    
    st.session_state.type_of_request = type_of_request
    if type_of_request == "to_interviewer":
      messages = openAIPrompts.get_questions_to_interviewer_completion_messages(job_title, seniority)
    else:
      messages = openAIPrompts.get_interview_questions_completion_messages(job_title, seniority)
    st.session_state.questions = fetch_questions(messages)

  st.title("Interview questions")

  if not st.session_state.questions:
    st.info("👈 Enter a job title and seniority in the sidebar to get started.")
  # 2. Always draw from session state, so questions survive button clicks.
  else:
    st.caption(
      f"{st.session_state.seniority} · {st.session_state.job_title} · "
      f"{len(st.session_state.questions)} questions"
    )
    render_questions(st.session_state.questions)

    # 3. Load more: continue the saved conversation and add the new questions.
    if st.button("Load 5 more questions", icon="➕"):
      messages = openAIPrompts.generate_more_questions_prompt(st.session_state.messages)
      st.session_state.questions = st.session_state.questions + fetch_questions(messages)
      st.rerun()
