import streamlit as st

INTERVIEWER_AVATAR = ":material/support_agent:"
CANDIDATE_AVATAR = ":material/person:"


def render_interview_chat(transcript):
  """The interview so far as chat bubbles, one per turn."""
  for turn in transcript:
    if turn["role"] == "interviewer":
      with st.chat_message("assistant", avatar=INTERVIEWER_AVATAR):
        st.markdown(turn["text"])
    else:
      with st.chat_message("user", avatar=CANDIDATE_AVATAR):
        # st.text, not st.markdown: show the answer exactly as typed, without turning symbols into formatting.
        st.text(turn["text"])
