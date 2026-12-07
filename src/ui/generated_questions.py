import streamlit as st

def render_questions (questions):
  for i, item in enumerate(questions, start=1):
    if st.session_state.type_of_request == "to_candidate":
      with st.expander(f"Q{i}. {item.question}"):
        tab1, tab2, tab3 = st.tabs(["Answer", "Explanation", "Example"])
        tab1.write(item.answer)
        tab2.write(item.detailed_explanation)
        tab3.info(item.example)
    else:
      with st.expander(f"Q{i}. {item.question}"):
        st.write(f":yellow-background[Why ask this question?:] {item.why_ask}")
        st.write(f":yellow-background[What to listen for?:] {item.what_to_listen_for}")