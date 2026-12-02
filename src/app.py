import streamlit as st;

st.title("Interview Questions App")
st.caption("Helps you prepare questions based on your role")

st.sidebar.header("Enter Job Details");
job_title=st.sidebar.text_input("Job Title")
seniority=st.sidebar.selectbox("Seniority level", ["Junior","Mid-Senior", "Senior"])
submitted=st.sidebar.button("Submit")

if(submitted):
  if(not job_title.strip()):
    st.warning("Please enter a job title.")
  else:
    st.write(" Job title: ", job_title)
    st.write(" Job Seniority: ", seniority)
    