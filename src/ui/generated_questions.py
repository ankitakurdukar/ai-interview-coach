import streamlit as st

def render_questions (questions, start_number=1):
  for i, item in enumerate(questions, start=start_number):
    if st.session_state.type_of_request == "to_candidate":
      # Collapsed by default: try answering first, then open the sample answer.
      with st.expander(f"**Q{i}.** {item.question}", icon=":material/help:"):
        tab1, tab2, tab3, tab4 = st.tabs(["Your answer",
                                    ":material/lightbulb: Sample Answer",
                                    ":material/menu_book: Explanation",
                                    ":material/work: Example"])
        with tab1.container():
          # The answers are read from session state when "Evaluate answers" is clicked.
          st.text_area("Your answer", label_visibility="collapsed", placeholder="Type your answer here...",
                       key=f"answer_{st.session_state.get('list_id', 0)}_{i}", height=100, max_chars=400)

        tab2.write(item.answer)
        tab3.write(item.detailed_explanation)
        tab4.info(item.example, icon=":material/tips_and_updates:")
    else:
      with st.expander(f"**Q{i}.** {item.question}", icon=":material/forum:"):
        tab1, tab2 = st.tabs([":material/target: Why ask this",
                              ":material/hearing: What to listen for"])
        tab1.write(item.why_ask)
        tab2.write(item.what_to_listen_for)
