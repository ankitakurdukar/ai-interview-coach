import streamlit as st
import config

PROMPT_TYPES = ["zero_shot (default)", "few_shot", "chain_of_thought"]

DEFAULT_AI_SETTINGS = {
  "prompt_type": PROMPT_TYPES[0],
  "model": config.MODELS[0],
  "reasoning_effort": "medium",
  "verbosity": "medium",
}

def _init_ai_settings():
  for name, value in DEFAULT_AI_SETTINGS.items():
    if name not in st.session_state:
      st.session_state[name] = value

def _save_ai_settings():
  """Runs when Save is clicked, before the app reruns: apply the drafts, close the expander, confirm."""
  for name in DEFAULT_AI_SETTINGS:
    st.session_state[name] = st.session_state[f"draft_{name}"]
  # The expander has key="ai_settings_open", so setting its key to False closes it.
  st.session_state.ai_settings_open = False
  st.toast("AI settings saved", icon=":material/check_circle:")

def render_ai_settings():
  """AI settings live outside the request form, in an expander that closes after saving."""
  with st.sidebar.container(border=True):
    # key + on_change="rerun" let us open and close the expander from code.
    with st.expander("**:material/tune: AI settings**", key="ai_settings_open", on_change="rerun"):
      # The widgets hold drafts ("draft_..."); they only apply when Save is clicked.
      st.pills("Prompt type", PROMPT_TYPES, default=st.session_state.prompt_type, required=True,
               key="draft_prompt_type",
               help="Few-shot and chain-of-thought prompts are more advanced and may yield better results, "
                    "but they take longer to run.")
      st.selectbox("Model", config.MODELS, index=config.MODELS.index(st.session_state.model), key="draft_model")
      st.select_slider("Reasoning effort", config.REASONING_EFFORTS, value=st.session_state.reasoning_effort,
                       key="draft_reasoning_effort",
                       help="How much the model thinks before answering. Higher = slower, more tokens.")
      st.select_slider("Verbosity", config.VERBOSITY_LEVELS, value=st.session_state.verbosity,
                       key="draft_verbosity", help="How long and detailed the answers are.")
      st.button("Save", type="primary", icon=":material/check:", use_container_width=True,
                on_click=_save_ai_settings)
    # The saved settings, visible even when the expander is closed.
    st.caption(f"{st.session_state.model} · {st.session_state.prompt_type} · "
               f"reasoning: {st.session_state.reasoning_effort} · verbosity: {st.session_state.verbosity}")

def render_form():
  _init_ai_settings()

  # enter_to_submit=False hides the "Press Enter to submit form" hint, which overlaps the
  # placeholder in the narrow sidebar. With two submit buttons, Enter can't know which one you meant anyway.
  with st.sidebar.form("request_form", width="stretch", enter_to_submit=False):
    st.markdown("### :material/work: Your target role")
    st.caption("We tailor every question to this role and level.")
    job_title = st.text_input("Job title", placeholder="e.g. Backend Developer",max_chars=50, required=True)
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

  render_ai_settings()

  st.sidebar.caption(":material/info: Questions are AI-generated. Double-check facts before your interview.")
  return job_details
