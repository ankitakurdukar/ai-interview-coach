import streamlit as st

from config import MAX_QUESTIONS
from services.interview import get_interview_questions, get_questions_to_interviewer
from ui.job_details_form import render_form
from ui.generated_questions import render_questions
from ui.theme import hero
import prompts.openai as openAIPrompts

AI_SETTING_NAMES = ["prompt_type", "model", "reasoning_effort", "verbosity"]

def fetch_questions(messages):
  """Ask the model for questions. Saves the conversation and returns the new questions."""
  with st.spinner("Preparing your questions…"):
    try:
      # Each mode has its own schema, so call the matching service.
      if st.session_state.type_of_request == "to_interviewer":
        result = get_questions_to_interviewer(messages)
      else:
        result = get_interview_questions(messages)
    except Exception as error:
      print(f"Question generation failed: {error!r}")  # details for you in the terminal, not for users
      st.error("Couldn't generate questions. Please try again in a moment.", icon=":material/error:")
      st.stop()
  new_questions = result.questions
  # Only filled for chain-of-thought: the model's step-by-step analysis.
  st.session_state.reasoning = getattr(result, "reasoning", None)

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
    type_of_request, job_title, seniority, prompt_type = job_details
    # Keep the role in session state so the caption survives reruns.
    st.session_state.job_title = job_title
    st.session_state.seniority = seniority
    st.session_state.prompt_type = prompt_type
    # Freeze the AI settings for this list, so "Load more" uses the same ones even if you change them.
    st.session_state.active_settings = {name: st.session_state[name] for name in AI_SETTING_NAMES}

    st.session_state.type_of_request = type_of_request
    if type_of_request == "to_interviewer":
      messages = openAIPrompts.get_questions_to_interviewer_completion_messages(job_title, seniority, prompt_type)
    else:
      messages = openAIPrompts.get_interview_questions_completion_messages(job_title, seniority, prompt_type)
    st.session_state.questions = fetch_questions(messages)
    # A new role starts a fresh list, so there are no earlier questions yet.
    st.session_state.new_batch_start = 0

  if not st.session_state.questions:
    hero(
      "Interview questions",
      "Tell us the role you're preparing for and get questions tailored to it.",
      small=True,
    )
    with st.container(border=True):
      st.markdown("#### :material/arrow_back: Start in the sidebar")
      st.write("1. Enter the **job title**, e.g. *Backend Developer*.")
      st.write("2. Pick your **seniority**.")
      st.write("3. Choose **Questions to practise** or **Questions to ask the interviewer**.")
  # 2. Always draw from session state, so questions survive button clicks.
  else:
    is_interviewer_mode = st.session_state.type_of_request == "to_interviewer"
    hero(
      "Questions to ask the interviewer" if is_interviewer_mode else "Questions to practise",
      "Show genuine interest and learn about the team." if is_interviewer_mode
      else "Try answering each question first, then open it to compare.",
      chips=[st.session_state.job_title, st.session_state.seniority,
             f"{len(st.session_state.questions)} questions"],
      small=True,
    )
    if st.session_state.get("reasoning"):
      with st.expander("How the AI reasoned (chain-of-thought)", icon=":material/psychology:"):
        st.write(st.session_state.reasoning)

    # Older batches go into one collapsed section; the newest batch stays visible.
    batch_start = st.session_state.get("new_batch_start", 0)
    earlier_questions = st.session_state.questions[:batch_start]
    latest_questions = st.session_state.questions[batch_start:]
    if earlier_questions:
      with st.expander(f"Earlier questions ({len(earlier_questions)})", icon=":material/history:"):
        render_questions(earlier_questions, start_number=1)
      st.markdown("##### :material/fiber_new: Latest questions")
    render_questions(latest_questions, start_number=batch_start + 1)

    # 3. Load more: continue the saved conversation and add the new questions.
    st.write("")
    if len(st.session_state.questions) < MAX_QUESTIONS and st.button("Load 5 more questions", icon=":material/add:", use_container_width=True):
      messages = openAIPrompts.generate_more_questions_prompt(st.session_state.messages)
      new_questions = fetch_questions(messages)
      # Everything loaded so far becomes "earlier"; the new batch starts here.
      st.session_state.new_batch_start = len(st.session_state.questions)
      st.session_state.questions = st.session_state.questions + new_questions
      st.rerun()
