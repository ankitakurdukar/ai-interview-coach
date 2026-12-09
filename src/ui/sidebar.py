import streamlit as st

from ui.ai_settings import init_ai_settings, render_ai_settings
from ui.role_form import stop_editing_role, render_role_form, render_role_summary

def render_sidebar():
  """Role form (or its one-line summary), AI settings and the AI note. Returns job_details when submitted."""
  # First, so the role form can read the AI settings (prompt_type) on the very first run.
  init_ai_settings()

  # Show the full form before the first list, while editing, or when the last title was invalid.
  has_questions = bool(st.session_state.get("questions"))
  show_form = st.session_state.get("editing_role", True) or not has_questions
  job_details = None
  if show_form:
    job_details = render_role_form()
    if has_questions:
      st.sidebar.button("Cancel", type="tertiary", key="cancel_edit_role", on_click=stop_editing_role)
  else:
    render_role_summary()

  render_ai_settings()

  st.sidebar.caption(":material/info: Questions are AI-generated. Double-check facts before your interview.")
  return job_details
