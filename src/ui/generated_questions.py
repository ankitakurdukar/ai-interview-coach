import streamlit as st

def render_questions (questions, start_number=1):
  for i, item in enumerate(questions, start=start_number):
    if st.session_state.type_of_request == "to_candidate":
      # Collapsed by default: try answering first, then open the sample answer.
      with st.expander(f"**Q{i}.** {item.question}", icon=":material/help:"):
        tab1, tab2, tab3 = st.tabs([":material/lightbulb: Answer",
                                    ":material/menu_book: Explanation",
                                    ":material/work: Example"])
        tab1.write(item.answer)
        tab2.write(item.detailed_explanation)
        tab3.info(item.example, icon=":material/tips_and_updates:")
    else:
      with st.expander(f"**Q{i}.** {item.question}", icon=":material/forum:"):
        tab1, tab2 = st.tabs([":material/target: Why ask this",
                              ":material/hearing: What to listen for"])
        tab1.write(item.why_ask)
        tab2.write(item.what_to_listen_for)
