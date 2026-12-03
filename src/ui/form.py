import streamlit as st

def render_form():
  with st.sidebar.form("request_form",width="stretch"):
    st.header("Enter Job Details")
    job_title = st.text_input("Job Title")
    seniority=st.selectbox("Seniority level", ["Junior","Mid-Senior", "Senior"])
    submitted=st.form_submit_button("Submit")
    if submitted:
      if not job_title.strip():
        st.warning("Please enter a job title")
      else:
        return job_title.strip(),seniority