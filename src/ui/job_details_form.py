import streamlit as st

def render_form():
  with st.sidebar.form("request_form",width="stretch"):
    st.header("Enter Job Details")
    job_title = st.text_input("Job title", placeholder="e.g. Backend Developer")
    seniority=st.segmented_control("Seniority", ["Junior", "Mid-Senior", "Senior"], default="Junior")
    submitted=st.form_submit_button("Generate questions", type="primary")
    if submitted:
      if not job_title.strip():
        st.warning("Please enter a job title")
      else:
        return job_title.strip(),seniority