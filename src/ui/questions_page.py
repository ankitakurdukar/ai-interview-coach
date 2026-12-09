import streamlit as st

from config import MAX_QUESTIONS
from prompts import messages as chat_messages
from services.interview_service import (
  evaluate_candidate_answers, generate_interviewer_questions, generate_practice_questions,
)
from ui.ai_settings import current_ai_settings, describe_ai_settings
from ui.evaluation_dialog import show_evaluation_dialog
from ui.question_list import render_question_list
from ui.sidebar import render_sidebar
from ui.theme import NOTICE_CSS, hero
from ui.usage_panel import render_usage_panel

def fetch_questions(messages):
  """Ask the model for questions. Returns the new questions."""
  with st.spinner("Preparing your questions…"):
    try:
      # Each mode has its own schema, so call the matching service.
      if st.session_state.type_of_request == "to_interviewer":
        result = generate_interviewer_questions(messages)
      else:
        result = generate_practice_questions(messages)
    except Exception as error:
      print(f"Question generation failed: {error!r}")  # details for you in the terminal, not for users
      st.error("Couldn't generate questions. Please try again in a moment.", icon=":material/error:")
      st.stop()
  if not result.is_valid_role:
    # The model decided the job title isn't a real role: show its message instead of questions.
    st.session_state.role_warning = (result.invalid_role_message
      or "I can only prepare questions for real job titles. Please check the job title.")
    return []
  new_questions = result.questions
  # Only filled for chain-of-thought: the model's step-by-step analysis.
  st.session_state.reasoning = getattr(result, "reasoning", None)

  return new_questions


def start_new_list(type_of_request, job_title, seniority):
  """Start a new conversation for this role with the current AI settings."""
  # Keep the role in session state so the caption survives reruns.
  st.session_state.job_title = job_title
  st.session_state.seniority = seniority
  # Freeze the AI settings for this list, so "Load more" uses the same ones even if you change them.
  st.session_state.active_settings = current_ai_settings()
  prompt_type = st.session_state.active_settings["prompt_type"]

  st.session_state.type_of_request = type_of_request
  # Each new list gets its own id, used in the answer box keys (answer_<list_id>_<number>).
  # Reusing the same keys would bring back answers typed for the previous role.
  st.session_state.list_id = st.session_state.get("list_id", 0) + 1
  st.session_state.role_warning = None
  if type_of_request == "to_interviewer":
    messages = chat_messages.build_interviewer_question_messages(job_title, seniority, prompt_type)
  else:
    messages = chat_messages.build_practice_question_messages(job_title, seniority, prompt_type)
  # Kept for "Load more", which sends these again plus the list of questions you already have.
  st.session_state.messages = messages
  st.session_state.questions = fetch_questions(messages)
  # A new role starts a fresh list, so there are no earlier questions yet.
  st.session_state.new_batch_start = 0
  if st.session_state.questions:
    # Rerun once, so the sidebar collapses the role into its one-line summary right away.
    st.rerun()

def render_settings_changed_notice():
  """If the AI settings were changed after this list was made, offer to regenerate with the new ones."""
  if current_ai_settings() == st.session_state.active_settings:
    return
  st.html(NOTICE_CSS)
  with st.container(key="settings_changed_notice"):
    st.markdown("**:material/warning: Your AI settings changed**")
    st.markdown(f"These questions used: {describe_ai_settings(st.session_state.active_settings)}  \n"
                f"New settings: **{describe_ai_settings(current_ai_settings())}**")
    st.caption("*Load more* keeps the old settings. Regenerate to start a new list with the new ones.")
    if st.button("Regenerate questions", icon=":material/refresh:", type="primary",
                 help="Starts a new list for the same role. Typed answers aren't kept."):
      start_new_list(st.session_state.type_of_request, st.session_state.job_title, st.session_state.seniority)

def render_questions_page():
  # st.session_state survives reruns; plain variables are reset on every click.
  if "questions" not in st.session_state:
    st.session_state.questions = []
    st.session_state.messages = []
    st.session_state.type_of_request = "to_candidate"

  # 1. Submit: start a new conversation for this role.
  job_details = render_sidebar()
  if job_details:
    type_of_request, job_title, seniority, _prompt_type = job_details
    start_new_list(type_of_request, job_title, seniority)

  if not st.session_state.questions:
    if st.session_state.get("role_warning"):
      st.warning(st.session_state.role_warning, icon=":material/info:")
    hero(
      "Interview questions",
      "Tell us the role you're preparing for and get questions tailored to it.",
      small=True,
    )
    with st.container(border=True):
      st.markdown("#### :material/arrow_back: Start in the sidebar")
      st.write("1. Enter the **job title**, e.g. *Backend Developer*.")
      st.write("2. Pick your **seniority**.")
      st.write("3. Choose **Questions to practice** or **Questions to ask the interviewer**.")
    if st.session_state.get("show_usage"):
      render_usage_panel()  # also here: a rejected job title still used tokens
  # 2. Always draw from session state, so questions survive button clicks.
  else:
    is_interviewer_mode = st.session_state.type_of_request == "to_interviewer"
    # Where the newest "Load more" batch starts (0 = only one batch so far).
    batch_start = st.session_state.get("new_batch_start", 0)
    hero(
      "Questions to ask the interviewer" if is_interviewer_mode else "Questions to practice",
      "Show genuine interest and learn about the team." if is_interviewer_mode
      else "Try answering each question first, then open it to compare.",
      chips=[st.session_state.job_title, st.session_state.seniority,
             f"{len(st.session_state.questions)} questions"]
            + ([f"{len(st.session_state.questions) - batch_start} new"] if batch_start else []),
      small=True,
    )
    render_settings_changed_notice()
    if st.session_state.get("show_usage"):
      render_usage_panel()  # near the top, so it's visible without scrolling
    if st.session_state.get("reasoning"):
      with st.expander("How the AI reasoned (chain-of-thought)", icon=":material/psychology:"):
        st.write(st.session_state.reasoning)

    # One list; after "Load more" the newest batch is marked "New" instead of a separate section.
    # The whole list folds into one line, so the buttons below are easy to reach.
    # An expander only hides its content: closed, the answer boxes keep what you typed.
    # Keep this label fixed: Streamlit treats a changed label as a new widget and resets it to closed.
    # No on_change="rerun", so folding it doesn't rerun the app and stop a running request.
    with st.expander("**Questions**", icon=":material/list:", expanded=True,
                     key=f"questions_section_{st.session_state.get('list_id', 0)}"):  # a new list starts open
      render_question_list(st.session_state.questions, new_from=batch_start + 1 if batch_start else None)

    # 3. Load more: continue the saved conversation and add the new questions.
    st.write("")

    # Only "Questions to practice" has answer boxes, so only there can answers be evaluated.
    if not is_interviewer_mode and st.button("Evaluate answers", type="primary", icon=":material/check_circle:",
                                             use_container_width=True):
      # The number matches the Q-number shown on screen, so results can be matched back.
      list_id = st.session_state.get("list_id", 0)
      answers = [{"number": i, "question": q.question, "answer": st.session_state.get(f"answer_{list_id}_{i}", "")}
           for i, q in enumerate(st.session_state.questions, start=1)
           if st.session_state.get(f"answer_{list_id}_{i}", "").strip()]
      if not answers:
        st.warning("Answer at least one question first.")
      else:
        try:
          with st.spinner("Evaluating results…"):
            messages = chat_messages.build_evaluation_messages(
                      st.session_state.job_title, st.session_state.seniority, answers, st.session_state.active_settings["prompt_type"])
            evaluation_results = evaluate_candidate_answers(messages).evaluations
        except Exception as error:
          print(f"Answer evaluation failed: {error!r}")  # details for you in the terminal, not for users
          st.error("Couldn't evaluate your answers. Please try again in a moment.", icon=":material/error:")
        else:
          show_evaluation_dialog(evaluation_results, answers)
      
    if len(st.session_state.questions) >= MAX_QUESTIONS:
      st.caption(f":material/info: You've reached the maximum of {MAX_QUESTIONS} questions for this role. "
                 "Submit the role again to start a new list.")
    elif st.button("Load 5 more questions", icon=":material/add:", use_container_width=True):
      previous_questions = [item.question for item in st.session_state.questions]
      messages = chat_messages.add_load_more_request(st.session_state.messages, previous_questions)
      new_questions = fetch_questions(messages)
      # The new batch starts here; those questions get the "New" badge.
      st.session_state.new_batch_start = len(st.session_state.questions)
      st.session_state.questions = st.session_state.questions + new_questions
      st.rerun()
