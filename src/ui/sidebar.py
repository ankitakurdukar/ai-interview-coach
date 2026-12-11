import streamlit as st

from ui.ai_settings import init_ai_settings, render_ai_settings
from ui.role_form import render_role_form, render_role_summary

def render_sidebar(mock_interview=False):
  """Role form (or its one-line summary), AI settings and the AI note. Returns job_details when submitted.
  mock_interview: the sidebar of the mock interview page (one start button, its own "has content" check)."""
  # First, so the role form can read the AI settings (prompt_type) on the very first run.
  init_ai_settings()

  # Show the full form before the first list or interview, while editing, or when the last title was invalid.
  if mock_interview:
    has_content = bool(st.session_state.get("mock"))
  else:
    has_content = bool(st.session_state.get("questions"))
  show_form = st.session_state.get("editing_role", True) or not has_content
  job_details = None
  if show_form:
    job_details = render_role_form(can_collapse=has_content, mock_interview=mock_interview)
  else:
    render_role_summary("mock_interview" if mock_interview else None)

  render_ai_settings()
  # Developer view: tokens, cost and time per request. Off by default to keep the page about the questions.
  st.sidebar.toggle("Show usage", key="show_usage", help="Token usage, cost and time for each request")

  st.sidebar.caption(":material/info: Questions are AI-generated. Double-check facts before your interview.")
  return job_details
