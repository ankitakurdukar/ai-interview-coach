import streamlit as st

# Short labels, so the one-line role summary fits in the sidebar.
MODE_LABELS = {"to_candidate": "Practice", "to_interviewer": "Ask interviewer", "mock_interview": "Mock interview"}

def start_editing_role():
  st.session_state.editing_role = True

def stop_editing_role():
  st.session_state.editing_role = False

def render_role_summary(mode=None):
  """Collapsed target role: one line plus an edit icon.
  mode: which feature the role is for; defaults to the questions page's type_of_request."""
  mode = mode or st.session_state.get("type_of_request", "to_candidate")
  with st.sidebar.container(border=True):
    text_col, edit_col = st.columns([5, 1], vertical_alignment="center")
    text_col.markdown(f"**{st.session_state.job_title}**  \n"
                      f":gray[{st.session_state.seniority} · {MODE_LABELS[mode]}]")
    edit_col.button("", icon=":material/edit:", key="edit_role", type="tertiary", help="Edit role",
                    on_click=start_editing_role)

def render_role_form(can_collapse=False, mock_interview=False):
  """Job title + seniority. Returns job_details (type_of_request, job_title, seniority, prompt_type)
  when submitted with a valid title, else None.
  can_collapse: show an icon that folds the form back into the one-line summary (when a list exists).
  mock_interview: show one "Start mock interview" button instead of the two question buttons."""
  # The header with the collapse icon sits outside the form: inside a form only submit buttons are allowed.
  with st.sidebar.container(border=True):
    title_col, collapse_col = st.columns([5, 1], vertical_alignment="center")
    title_col.markdown("**:material/work: Your target role**")
    if can_collapse:
      collapse_col.button("", icon=":material/expand_less:", key="collapse_role", type="tertiary",
                          help="Collapse without changes", on_click=stop_editing_role)
    job_details = _render_role_fields(mock_interview)
  return job_details

def _render_role_fields(mock_interview=False):
  # enter_to_submit=False hides the "Press Enter to submit form" hint, which overlaps the
  # placeholder in the narrow sidebar. With two submit buttons, Enter can't know which one you meant anyway.
  # border=False: the container above already draws the border around header and form.
  with st.form("request_form", width="stretch", enter_to_submit=False, border=False):
    # Pre-filled with the current role when editing.
    job_title = st.text_input("Job title", value=st.session_state.get("job_title", ""),
                              placeholder="e.g. Backend Developer", max_chars=50, required=True)
    seniority = st.pills("Seniority", ["Junior", "Mid-Senior", "Senior"],
                         default=st.session_state.get("seniority", "Junior"), required=True)

    if mock_interview:
      started = st.form_submit_button("Start mock interview", type="primary", icon=":material/record_voice_over:",
                                      use_container_width=True)
      submitted, type_of_request = started, "mock_interview"
    else:
      practice = st.form_submit_button("Questions to practice", type="primary", icon=":material/school:",
                                       use_container_width=True)
      to_interviewer = st.form_submit_button("Questions to ask the interviewer", type="secondary",
                                             icon=":material/forum:", use_container_width=True)
      submitted = practice or to_interviewer
      type_of_request = "to_interviewer" if to_interviewer else "to_candidate"

    job_details = None
    if submitted:
      if not job_title.strip():
        st.warning("Please enter a job title")
      else:
        job_details = (type_of_request, job_title.strip(), seniority, st.session_state.prompt_type)
        st.session_state.editing_role = False  # collapse to the summary after this request
  return job_details
