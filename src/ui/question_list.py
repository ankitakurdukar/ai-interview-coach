import streamlit as st

# Streamlit draws its hint ("Press ⌘+Enter to apply • 934/1000") on top of the bottom of a text area,
# so long answers ran underneath it. Extra bottom padding keeps the text above the hint.
# Targets only the answer boxes: Streamlit adds the CSS class "st-key-<key>" to keyed widgets.
ANSWER_BOX_CSS = """<style>
[class*="st-key-answer_"] textarea { padding-bottom: 2rem; }
</style>"""

def render_question_list(questions, new_from=None):
  """All questions in one list. Questions numbered new_from and up get a "New" badge."""
  st.html(ANSWER_BOX_CSS)
  for i, item in enumerate(questions, start=1):
    badge = " :blue-badge[New]" if new_from and i >= new_from else ""
    if st.session_state.type_of_request == "to_candidate":
      # Collapsed by default: try answering first, then open the sample answer.
      # No key / on_change="rerun": opening a question must not rerun the app and stop a running request.
      with st.expander(f"**Q{i}.** {item.question}{badge}", icon=":material/help:"):
        tab1, tab2, tab3, tab4 = st.tabs(["Your answer",
                                    ":material/lightbulb: Sample Answer",
                                    ":material/menu_book: Explanation",
                                    ":material/work: Example"])
        with tab1.container():
          # The answers are read from session state when "Evaluate answers" is clicked.
          st.text_area("Your answer", label_visibility="collapsed", placeholder="Type your answer here...",
                       key=f"answer_{st.session_state.get('list_id', 0)}_{i}", height=160, max_chars=1000)

        tab2.write(item.answer)
        tab3.write(item.detailed_explanation)
        tab4.info(item.example, icon=":material/tips_and_updates:")
    else:
      with st.expander(f"**Q{i}.** {item.question}{badge}", icon=":material/forum:"):
        tab1, tab2 = st.tabs([":material/target: Why ask this",
                              ":material/hearing: What to listen for"])
        tab1.write(item.why_ask)
        tab2.write(item.what_to_listen_for)
