import streamlit as st
# from services.interview import save_evaluation_results  # TODO: download results as a file (see below)

@st.dialog("Evaluation results", icon=":material/check_circle:")
def render_evaluation_results (evaluation_results, answers):
  """evaluation_results come from the model; answers are the user's own questions and answers."""
  if not evaluation_results:
    # No st.rerun() here: it would close the dialog before the message can be read.
    st.warning("Couldn't evaluate your answers. Please try again.", icon=":material/error:")
    return

  # Show the user's original question and answer, matched by question number.
  answers_by_number = {item["number"]: item for item in answers}
  for item in evaluation_results:
    original = answers_by_number.get(item.question_number)
    if original is None:
      continue  # the model referred to a question we didn't send
    score = min(max(item.score, 1), 5)  # keep the score within 1-5, whatever the model returns
    with st.expander(f"**Q{item.question_number}.** {original['question']} · **{score}/5**",
                     icon=":material/forum:"):
      st.caption("Your answer")
      st.write(original["answer"])
      st.info(item.evaluation, icon=":material/rate_review:")

  # Answers the model skipped: show them, so it's visible instead of silently missing.
  evaluated_numbers = {item.question_number for item in evaluation_results}
  skipped = [number for number in answers_by_number if number not in evaluated_numbers]
  if skipped:
    st.warning("These answers weren't evaluated: " + ", ".join(f"Q{n}" for n in skipped)
               + ". Please try again.", icon=":material/error:")

  # TODO: "Save" should download the results as a file (e.g. st.download_button). Disabled for now.
  # if st.button("Save evaluation results", type="primary", icon=":material/check:", use_container_width=True,
  #           on_click=save_evaluation_results, args=()):
  #   st.toast("Evaluation results saved", icon=":material/check_circle:")
