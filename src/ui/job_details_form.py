import streamlit as st

def render_form():
  with st.sidebar.form("request_form",width="stretch"):
    st.header("Enter Job Details")
    job_title = st.text_input("Job title", placeholder="e.g. Backend Developer")
    seniority=st.segmented_control("Seniority", ["Junior", "Mid-Senior", "Senior"], default="Junior")
    
    submitted=st.form_submit_button("Questions to practise", type="primary", use_container_width=True)
    submitted_to_interviewer=st.form_submit_button("Questions to ask the interviewer",
                                                   type="secondary", use_container_width=True)
    type_of_request="to_interviewer" if submitted_to_interviewer else "to_candidate"

    if submitted or submitted_to_interviewer:
      if not job_title.strip():
        st.warning("Please enter a job title")
      else:
        return type_of_request, job_title.strip(), seniority