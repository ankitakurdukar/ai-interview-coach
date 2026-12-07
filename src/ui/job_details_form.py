import streamlit as st

def render_form():
  # enter_to_submit=False hides the "Press Enter to submit form" hint, which overlaps the
  # placeholder in the narrow sidebar. With two submit buttons, Enter can't know which one you meant anyway.
  with st.sidebar.form("request_form", width="stretch", enter_to_submit=False):
    st.markdown("### :material/work: Your target role")
    st.caption("We tailor every question to this role and level.")
    job_title = st.text_input("Job title", placeholder="e.g. Backend Developer")
    seniority=st.pills("Seniority", ["Junior", "Mid-Senior", "Senior"], default="Junior", required=True)
    
    submitted=st.form_submit_button("Questions to practise", type="primary", icon=":material/school:",
                                   use_container_width=True)
    submitted_to_interviewer=st.form_submit_button("Questions to ask the interviewer", type="secondary",
                                                   icon=":material/forum:", use_container_width=True)
    type_of_request="to_interviewer" if submitted_to_interviewer else "to_candidate"

    job_details = None
    if submitted or submitted_to_interviewer:
      if not job_title.strip():
        st.warning("Please enter a job title")
      else:
        job_details = (type_of_request, job_title.strip(), seniority)

  st.sidebar.caption(":material/info: Questions are AI-generated. Double-check facts before your interview.")
  return job_details
