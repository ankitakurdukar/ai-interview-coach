import streamlit as st

def render_questions (questions):
  for i, item in enumerate(questions, start=1):
    with st.expander(f"Q{i}. {item.question}"):
      st.markdown(item.answer)
      with st.expander("Explanation.."):
        st.markdown(item.detailed_explanation)
        st.markdown(f":yellow-background[Example: {item.example}]")