import streamlit as st

from config import MAX_QUESTIONS
from services.interview import evaluate_candidate_answers, get_interview_questions, get_questions_to_interviewer
from ui.evaluation_results_popup import render_evaluation_results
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
  if not result.is_valid_role:
    # The model decided the job title isn't a real role: show its message instead of questions.
    st.session_state.role_warning = (result.invalid_role_message
      or "I can only prepare questions for real job titles. Please check the job title.")
    return []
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
    # Each new list gets its own id, used in the answer box keys (answer_<list_id>_<number>).
    # Reusing the same keys would bring back answers typed for the previous role.
    st.session_state.list_id = st.session_state.get("list_id", 0) + 1
    st.session_state.role_warning = None
    if type_of_request == "to_interviewer":
      messages = openAIPrompts.get_questions_to_interviewer_completion_messages(job_title, seniority, prompt_type)
    else:
      messages = openAIPrompts.get_interview_questions_completion_messages(job_title, seniority, prompt_type)
    st.session_state.questions = fetch_questions(messages)
    # A new role starts a fresh list, so there are no earlier questions yet.
    st.session_state.new_batch_start = 0
    if st.session_state.questions:
      # Rerun once, so the sidebar collapses the role into its one-line summary right away.
      st.rerun()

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
      with st.expander(f"**Earlier questions ({len(earlier_questions)})**", icon=":material/history:"):
        render_questions(earlier_questions, start_number=1)
      st.markdown("##### :material/fiber_new: Latest questions")
    render_questions(latest_questions, start_number=batch_start + 1)

    # 3. Load more: continue the saved conversation and add the new questions.
    st.write("")

    # Only "Questions to practise" has answer boxes, so only there can answers be evaluated.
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
            messages = openAIPrompts.evaluate_candidate_answers_completion_messages(
                      st.session_state.job_title, st.session_state.seniority, answers, st.session_state.active_settings["prompt_type"])
            evaluation_results = evaluate_candidate_answers(messages).evaluations
        except Exception as error:
          print(f"Answer evaluation failed: {error!r}")  # details for you in the terminal, not for users
          st.error("Couldn't evaluate your answers. Please try again in a moment.", icon=":material/error:")
        else:
          render_evaluation_results(evaluation_results, answers)
      
    if len(st.session_state.questions) >= MAX_QUESTIONS:
      st.caption(f":material/info: You've reached the maximum of {MAX_QUESTIONS} questions for this role. "
                 "Submit the role again to start a new list.")
    elif st.button("Load 5 more questions", icon=":material/add:", use_container_width=True):
      messages = openAIPrompts.generate_more_questions_prompt(st.session_state.messages)
      new_questions = fetch_questions(messages)
      # Everything loaded so far becomes "earlier"; the new batch starts here.
      st.session_state.new_batch_start = len(st.session_state.questions)
      st.session_state.questions = st.session_state.questions + new_questions
      st.rerun()
