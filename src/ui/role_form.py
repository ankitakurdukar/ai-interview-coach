import streamlit as st

# Short labels, so the one-line role summary fits in the sidebar.
MODE_LABELS = {"to_candidate": "Practise", "to_interviewer": "Ask interviewer"}

def start_editing_role():
  st.session_state.editing_role = True

def stop_editing_role():
  st.session_state.editing_role = False

def render_role_summary():
  """Collapsed target role: one line plus an edit icon."""
  with st.sidebar.container(border=True):
    text_col, edit_col = st.columns([5, 1], vertical_alignment="center")
    text_col.markdown(f"**{st.session_state.job_title}**  \n"
                      f":gray[{st.session_state.seniority} · {MODE_LABELS[st.session_state.type_of_request]}]")
    edit_col.button("", icon=":material/edit:", key="edit_role", type="tertiary", help="Edit role",
                    on_click=start_editing_role)

def render_role_form():
  """Job title + seniority. Returns job_details when submitted with a valid title, else None."""
  # enter_to_submit=False hides the "Press Enter to submit form" hint, which overlaps the
  # placeholder in the narrow sidebar. With two submit buttons, Enter can't know which one you meant anyway.
  with st.sidebar.form("request_form", width="stretch", enter_to_submit=False):
    st.markdown("**:material/work: Your target role**")
    # Pre-filled with the current role when editing.
    job_title = st.text_input("Job title", value=st.session_state.get("job_title", ""),
                              placeholder="e.g. Backend Developer", max_chars=50, required=True)
    seniority = st.pills("Seniority", ["Junior", "Mid-Senior", "Senior"],
                         default=st.session_state.get("seniority", "Junior"), required=True)

    submitted = st.form_submit_button("Questions to practise", type="primary", icon=":material/school:",
                                      use_container_width=True)
    submitted_to_interviewer = st.form_submit_button("Questions to ask the interviewer", type="secondary",
                                                     icon=":material/forum:", use_container_width=True)
    type_of_request = "to_interviewer" if submitted_to_interviewer else "to_candidate"

    job_details = None
    if submitted or submitted_to_interviewer:
      if not job_title.strip():
        st.warning("Please enter a job title")
      else:
        job_details = (type_of_request, job_title.strip(), seniority, st.session_state.prompt_type)
        st.session_state.editing_role = False  # collapse to the summary after this request
  return job_details
