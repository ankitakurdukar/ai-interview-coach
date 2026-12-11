import streamlit as st

from config import MAX_INTERVIEW_QUESTIONS
from prompts import messages as chat_messages
from services.interview_service import evaluate_candidate_answers, generate_mock_interview_turn
from ui.ai_settings import current_ai_settings, describe_ai_settings
from ui.evaluation_dialog import show_evaluation_dialog
from ui.interview_chat import render_interview_chat
from ui.sidebar import render_sidebar
from ui.theme import NOTICE_CSS, hero
from ui.usage_panel import render_usage_panel

# Everything about the current interview lives in one dict, st.session_state.mock, separate from the
# questions page, so the two pages never overwrite each other's settings, history or reasoning.
#   job_title, seniority  the role
#   settings              the AI settings frozen when the interview started
#   transcript            [{"role": "interviewer" | "candidate", "text": str, "local": bool}]
#   questions_asked       how many turns the model has asked (local closing message not counted)
#   reasoning             the interviewer's private notes from the last turn (chain-of-thought only)
#   answers, evaluations  set when the interview is finished

CLOSING_MESSAGE = (
  "Thank you, that was my last question. Click **End interview & get feedback** to see how you did."
)


def _ask_interviewer(interview):
  """One interviewer turn: send the whole conversation, add the reply to the transcript.
  Returns "ok", "invalid_role" or "error"."""
  messages = chat_messages.build_mock_interview_messages(
    interview["job_title"], interview["seniority"], interview["settings"]["prompt_type"], interview["transcript"])
  with st.spinner("The interviewer is thinking…"):
    try:
      result = generate_mock_interview_turn(messages, interview["settings"])
    except Exception as error:
      print(f"Mock interview turn failed: {error!r}")  # details for you in the terminal, not for users
      return "error"  # the caller shows the message, so it survives the page's rerun

  # The role check only matters before the interview starts; later turns can't reject the role.
  if not interview["transcript"] and not result.is_valid_role:
    st.session_state.mock_role_warning = (result.invalid_role_message
      or "I can only run mock interviews for real job titles. Please check the job title.")
    return "invalid_role"

  interview["transcript"].append({"role": "interviewer", "text": result.message, "local": False})
  interview["questions_asked"] += 1
  # Only filled for chain-of-thought: the interviewer's private notes before this turn.
  interview["reasoning"] = getattr(result, "reasoning", None)
  return "ok"


def start_interview(job_title, seniority):
  """Start a new interview for this role with the current AI settings."""
  st.session_state.job_title = job_title
  st.session_state.seniority = seniority
  st.session_state.mock_role_warning = None
  interview = {
    "job_title": job_title, "seniority": seniority,
    # Frozen for the whole interview, like a question list's active_settings.
    "settings": current_ai_settings(),
    "transcript": [], "questions_asked": 0, "reasoning": None,
    "answers": None, "evaluations": None,
  }
  status = _ask_interviewer(interview)
  if status == "ok":
    st.session_state.mock = interview
    st.rerun()  # so the sidebar collapses the role into its one-line summary right away
  st.session_state.mock = None
  if status == "error":
    st.error("The interviewer couldn't start. Please try again in a moment.", icon=":material/error:")


def submit_answer(interview, text):
  """Add the candidate's answer, then the interviewer's next question (or the closing message)."""
  interview["transcript"].append({"role": "candidate", "text": text, "local": False})
  if interview["questions_asked"] >= MAX_INTERVIEW_QUESTIONS:
    # Written by the app, not the model, so it costs nothing and isn't sent back to the model.
    interview["transcript"].append({"role": "interviewer", "text": CLOSING_MESSAGE, "local": True})
  else:
    _ask_interviewer(interview)


def question_answer_pairs(transcript):
  """Each candidate answer paired with the interviewer turn before it, numbered for the evaluator."""
  pairs, question = [], None
  for turn in transcript:
    if turn["role"] == "interviewer" and not turn.get("local"):
      question = turn["text"]
    elif turn["role"] == "candidate" and question is not None:
      pairs.append({"number": len(pairs) + 1, "question": question, "answer": turn["text"]})
      question = None
  return pairs


def finish_interview(interview):
  """Score every answer with the app's existing evaluator (the same judge as on the questions page)."""
  answers = question_answer_pairs(interview["transcript"])
  try:
    with st.spinner("Evaluating your interview…"):
      messages = chat_messages.build_evaluation_messages(
        interview["job_title"], interview["seniority"], answers, interview["settings"]["prompt_type"])
      evaluations = evaluate_candidate_answers(messages, interview["settings"]).evaluations
  except Exception as error:
    print(f"Mock interview evaluation failed: {error!r}")  # details for you in the terminal, not for users
    st.error("Couldn't evaluate your interview. Please try again in a moment.", icon=":material/error:")
    return
  interview["answers"], interview["evaluations"] = answers, evaluations
  show_evaluation_dialog(evaluations, answers)


def _request_finish():
  # Button callback: runs before the page is drawn, so the evaluation happens at the top of the next run
  # and the whole page (header, chat, buttons) already shows the finished interview.
  st.session_state.mock_finish_requested = True


def render_settings_changed_notice(interview):
  """If the AI settings changed after the interview started, offer to restart it with the new ones."""
  if current_ai_settings() == interview["settings"]:
    return
  st.html(NOTICE_CSS)
  with st.container(key="settings_changed_notice"):
    st.markdown("**:material/warning: Your AI settings changed**")
    st.markdown(f"This interview uses: {describe_ai_settings(interview['settings'])}  \n"
                f"New settings: **{describe_ai_settings(current_ai_settings())}**")
    st.caption("The interview continues with its original settings. Restart to use the new ones.")
    if st.button("Restart interview with new settings", icon=":material/refresh:", type="primary",
                 help="Starts a new interview for the same role. This conversation isn't kept."):
      start_interview(interview["job_title"], interview["seniority"])


def render_start_screen():
  if st.session_state.get("mock_role_warning"):
    st.warning(st.session_state.mock_role_warning, icon=":material/info:")
  hero(
    "Mock interview",
    "An AI interviewer asks one question at a time. Answer as you would in a real interview, "
    "then get feedback on every answer.",
    chips=[f"{MAX_INTERVIEW_QUESTIONS} questions", "One at a time", "Feedback at the end"],
    small=True,
  )
  with st.container(border=True):
    st.markdown("#### :material/arrow_back: Start in the sidebar")
    st.write("1. Enter the **job title**, e.g. *Backend Developer*.")
    st.write("2. Pick your **seniority**.")
    st.write("3. Click **Start mock interview**.")
  if st.session_state.get("show_usage"):
    render_usage_panel()  # also here: a rejected job title still used tokens


def render_mock_interview_page():
  job_details = render_sidebar(mock_interview=True)
  if job_details:
    _type_of_request, job_title, seniority, _prompt_type = job_details
    start_interview(job_title, seniority)

  interview = st.session_state.get("mock")
  if not interview:
    render_start_screen()
    return
  if st.session_state.pop("mock_finish_requested", False):
    finish_interview(interview)

  finished = interview["evaluations"] is not None
  answered = sum(1 for turn in interview["transcript"] if turn["role"] == "candidate")
  hero(
    "Mock interview",
    "Interview finished. Open your feedback below." if finished
    else "Answer as you would in a real interview. Short is fine; specific is better.",
    chips=[interview["job_title"], interview["seniority"],
           f"{answered} answered" if finished
           else f"Question {min(interview['questions_asked'], MAX_INTERVIEW_QUESTIONS)} of {MAX_INTERVIEW_QUESTIONS}"],
    small=True,
  )
  render_settings_changed_notice(interview)
  if st.session_state.get("show_usage"):
    render_usage_panel()
    # Developer view only: the candidate shouldn't see the interviewer's private notes during the interview.
    if interview["reasoning"]:
      with st.expander("Interviewer's private notes (chain-of-thought)", icon=":material/psychology:"):
        st.write(interview["reasoning"])

  render_interview_chat(interview["transcript"])

  if finished:
    st.success("Interview finished. Well done for practising!", icon=":material/check_circle:")
    feedback_col, restart_col = st.columns(2)
    if feedback_col.button("Show feedback", type="primary", icon=":material/rate_review:", use_container_width=True):
      show_evaluation_dialog(interview["evaluations"], interview["answers"])
    if restart_col.button("Start a new interview", icon=":material/refresh:", use_container_width=True):
      start_interview(interview["job_title"], interview["seniority"])
    return

  last_turn = interview["transcript"][-1]
  if last_turn["role"] == "candidate":
    # The interviewer's reply failed (e.g. a network error): let the user ask again instead of being stuck.
    st.error("The interviewer couldn't respond. Please try again in a moment.", icon=":material/error:")
    if st.button("Ask the interviewer again", icon=":material/refresh:", use_container_width=True):
      if _ask_interviewer(interview) == "ok":
        st.rerun()

  if answered:
    st.button("End interview & get feedback", type="primary", icon=":material/flag:",
              use_container_width=True, on_click=_request_finish)

  # The answer box: only while the interviewer is waiting for an answer.
  waiting_for_answer = last_turn["role"] == "interviewer" and not last_turn.get("local")
  if waiting_for_answer:
    answer = st.chat_input("Type your answer…", max_chars=1000)
    if answer and answer.strip():
      submit_answer(interview, answer.strip())
      st.rerun()
