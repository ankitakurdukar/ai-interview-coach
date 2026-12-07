import streamlit as st

def render_questions (questions):
  for i, item in enumerate(questions, start=1):
    with st.expander(f"Q{i}. {item.question}"):
      tab1, tab2, tab3 = st.tabs(["Answer", "Explanation", "Example"])
      tab1.write(item.answer)
      tab2.write(item.detailed_explanation)
      tab3.info(item.example)