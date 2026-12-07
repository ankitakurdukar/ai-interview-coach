import streamlit as st
import config

PROMPT_TYPES = ["default(zero_shot)", "few_shot", "chain_of_thought"]

@st.dialog("AI settings")
def ai_settings_dialog():
  """Pop-up for the AI settings, kept separate from the job details form."""
  st.caption("Change how the AI generates questions. Applies to your next request.")
  prompt_type = st.selectbox("Prompt type", PROMPT_TYPES, index=PROMPT_TYPES.index(st.session_state.prompt_type),
                             help="Few-shot and chain-of-thought prompts are more advanced and may yield better results, " \
                             "but they take longer to run.")
  model = st.selectbox("Model", config.MODELS, index=config.MODELS.index(st.session_state.model))
  reasoning_effort = st.select_slider("Reasoning effort", config.REASONING_EFFORTS,
                                      value=st.session_state.reasoning_effort,
                                      help="How much the model thinks before answering. Higher = slower, more tokens.")
  verbosity = st.select_slider("Verbosity", config.VERBOSITY_LEVELS, value=st.session_state.verbosity,
                             help="How long and detailed the answers are.")
  if st.button("Save", type="primary", icon=":material/check:", use_container_width=True):
    st.session_state.prompt_type = prompt_type
    st.session_state.model = model
    st.session_state.reasoning_effort = reasoning_effort
    st.session_state.verbosity = verbosity
    st.rerun()

def render_form():
  if "prompt_type" not in st.session_state:
    st.session_state.prompt_type = PROMPT_TYPES[0]

  if "model" not in st.session_state:
    st.session_state.model = config.MODELS[0]
    st.session_state.reasoning_effort = "medium"
    st.session_state.verbosity = "medium"

  # enter_to_submit=False hides the "Press Enter to submit form" hint, which overlaps the
  # placeholder in the narrow sidebar. With two submit buttons, Enter can't know which one you meant anyway.
  with st.sidebar.form("request_form", width="stretch", enter_to_submit=False):
    st.markdown("### :material/work: Your target role")
    st.caption("We tailor every question to this role and level.")
    job_title = st.text_input("Job title", placeholder="e.g. Backend Developer")
    seniority=st.pills("Seniority", ["Junior", "Mid-Senior", "Senior"], default="Junior", required=True)
    
    submitted=st.form_submit_button("Questions to practise", type="primary", icon=":material/school:",
                                   use_container_width=True)
    submitted_to_interviewer=st.form_submit_button("Questions to ask the interviewer", type="secondary",
                                                   icon=":material/forum:", use_container_width=True)
    type_of_request="to_interviewer" if submitted_to_interviewer else "to_candidate"

    job_details = None
    if submitted or submitted_to_interviewer:
      if not job_title.strip():
        st.warning("Please enter a job title")
      else:
        job_details = (type_of_request, job_title.strip(), seniority, st.session_state.prompt_type)

  # AI settings live outside the request form and open in a pop-up.
  with st.sidebar.container(border=True):
    st.markdown("**:material/tune: AI settings**")
    st.caption(f"Prompt type: {st.session_state.prompt_type}")
    st.caption(f"Reasoning effort: {st.session_state.reasoning_effort}")
    st.caption(f"Verbosity: {st.session_state.verbosity}")
    if st.button("Adjust AI settings", icon=":material/tune:", use_container_width=True):
      ai_settings_dialog()

  st.sidebar.caption(":material/info: Questions are AI-generated. Double-check facts before your interview.")
  return job_details
