import os
from pydantic import BaseModel, Field
import streamlit as st;

from openai import OpenAI;
from dotenv import load_dotenv

from prompts.system import SYSTEM_PROMPT
from prompts.user import build_user_prompt
from prompts import fields as fieldPrompts

load_dotenv()

api_key=os.getenv("OPENROUTER_API_KEY")
if(not api_key):
  st.error("Missing OPENROUTER_API_KEY. Store it in you .env file")
  st.stop()

class Questionnaire (BaseModel):
  question: str
  answer: str = Field(description=fieldPrompts.ANSWER_FORMAT)
  example: str = Field(description=fieldPrompts.EXAMPLE_FORMAT)
  detailed_explanation: str = Field(description=fieldPrompts.DETAILED_EXPLANATION_FORMAT)

class QuestionnaireList(BaseModel):
  questions: list[Questionnaire]

client=OpenAI(base_url="https://openrouter.ai/api/v1", api_key=api_key)

def get_interview_questions(job_title, seniority):
  return client.chat.completions.parse(
    model="openai/gpt-5.4-mini",
    messages=[
      {"role":"system", "content": SYSTEM_PROMPT},
      {"role":"user", "content": build_user_prompt(job_title, seniority)}
    ],
    response_format=QuestionnaireList
  )

st.title("Interview Preparation App")
st.caption("Prepare yourself to questions based on your role")

with st.sidebar.form("request_form",width="stretch"):
  st.header("Enter Job Details")
  job_title = st.text_input("Job Title")
  seniority=st.selectbox("Seniority level", ["Junior","Mid-Senior", "Senior"])
  submitted=st.form_submit_button("Submit")

if(submitted):
  if(not job_title.strip()):
    st.warning("Please enter a job title.")
  else:
    with st.spinner("Generating questions ... "):
      response= get_interview_questions(job_title,seniority)
    questionnaire = response.choices[0].message.parsed.questions
    for i, item in enumerate(questionnaire, start=1):
      with st.expander(f"Q{i}. {item.question}"):
        st.markdown(item.answer)
        with st.expander("Explanation.."):
          st.markdown(item.detailed_explanation)
          st.markdown(f":yellow-background[Example: {item.example}]")
