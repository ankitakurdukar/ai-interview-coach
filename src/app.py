import streamlit as st
import config
import ui.interview_questions_generator as interview_questions_generator

if not config.OPENROUTER_API_KEY:
  st.error("Missing OPENROUTER_API_KEY. Store it in your .env file")
  st.stop()

interview_questions_generator.main()
