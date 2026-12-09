import streamlit as st
import config

PROMPT_TYPES = ["zero_shot (default)", "few_shot", "chain_of_thought"]

# Readable names for the sidebar; the values above stay unchanged for the prompt code.
PROMPT_TYPE_LABELS = {"zero_shot (default)": "Zero-shot", "few_shot": "Few-shot", "chain_of_thought": "Chain-of-thought"}
MODEL_LABELS = {
  "openai/gpt-6-luna": "GPT-6 Luna",
  "openai/gpt-6.1-sol": "GPT-6.1 Sol",
  "anthropic/claude-sonnet-5.5": "Claude Sonnet 5.5",
}
MODE_LABELS = {"to_candidate": "Practise", "to_interviewer": "Ask interviewer"}
LEVEL_LABELS = {"low": "Low", "medium": "Med", "high": "High"}  # short, so two dropdowns fit side by side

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

def _start_editing_role():
  st.session_state.editing_role = True

def _stop_editing_role():
  st.session_state.editing_role = False

def render_ai_settings():
  """Compact AI settings: one expander, dropdowns only, applied when Save is clicked."""
  # key + on_change="rerun" let us open and close the expander from code.
  with st.sidebar.expander("**AI settings**", icon=":material/tune:", key="ai_settings_open", on_change="rerun"):
    # The widgets hold drafts ("draft_..."); they only apply when Save is clicked.
    st.selectbox("Model", config.MODELS, index=config.MODELS.index(st.session_state.model),
                 format_func=lambda m: MODEL_LABELS.get(m, m), key="draft_model")
    st.selectbox("Prompt technique", PROMPT_TYPES, index=PROMPT_TYPES.index(st.session_state.prompt_type),
                 format_func=PROMPT_TYPE_LABELS.get, key="draft_prompt_type",
                 help="Few-shot adds examples; chain-of-thought makes the model reason step by step first.")
    reasoning_col, verbosity_col = st.columns(2)
    reasoning_col.selectbox("Reasoning", config.REASONING_EFFORTS,
                            index=config.REASONING_EFFORTS.index(st.session_state.reasoning_effort),
                            format_func=LEVEL_LABELS.get, key="draft_reasoning_effort", help="How much the model thinks. Higher = slower, more tokens.")
    verbosity_col.selectbox("Verbosity", config.VERBOSITY_LEVELS,
                            index=config.VERBOSITY_LEVELS.index(st.session_state.verbosity),
                            format_func=LEVEL_LABELS.get, key="draft_verbosity", help="How long and detailed the answers are.")
    st.button("Save", type="primary", icon=":material/check:", use_container_width=True, on_click=_save_ai_settings)
  # One-line summary of the saved settings, visible when the expander is closed.
  st.sidebar.caption(f"{MODEL_LABELS.get(st.session_state.model, st.session_state.model)} · "
                     f"{PROMPT_TYPE_LABELS[st.session_state.prompt_type]}")

def render_role_summary():
  """Collapsed target role: one line plus an edit icon."""
  with st.sidebar.container(border=True):
    text_col, edit_col = st.columns([5, 1], vertical_alignment="center")
    text_col.markdown(f"**{st.session_state.job_title}**  \n"
                      f":gray[{st.session_state.seniority} · {MODE_LABELS[st.session_state.type_of_request]}]")
    edit_col.button("", icon=":material/edit:", key="edit_role", type="tertiary", help="Edit role",
                    on_click=_start_editing_role)

def render_role_form():
  """Job title + seniority. Returns job_details when submitted with a valid title, else None."""
  # enter_to_submit=False hides the "Press Enter to submit form" hint, which overlaps the
  # placeholder in the narrow sidebar. With two submit buttons, Enter can't know which one you meant anyway.
  with st.sidebar.form("request_form", width="stretch", enter_to_submit=False):
    st.markdown("**:material/work: Your target role**")
    # Pre-filled with the current role when editing.
    job_title = st.text_input("Job title", value=st.session_state.get("job_title", ""),
                              placeholder="e.g. Backend Developer", max_chars=50, required=True)
    seniority = st.pills("Seniority", ["Junior", "Mid-Senior", "Senior"],
                         default=st.session_state.get("seniority", "Junior"), required=True)

    submitted = st.form_submit_button("Questions to practise", type="primary", icon=":material/school:",
                                      use_container_width=True)
    submitted_to_interviewer = st.form_submit_button("Questions to ask the interviewer", type="secondary",
                                                     icon=":material/forum:", use_container_width=True)
    type_of_request = "to_interviewer" if submitted_to_interviewer else "to_candidate"

    job_details = None
    if submitted or submitted_to_interviewer:
      if not job_title.strip():
        st.warning("Please enter a job title")
      else:
        job_details = (type_of_request, job_title.strip(), seniority, st.session_state.prompt_type)
        st.session_state.editing_role = False  # collapse to the summary after this request
  return job_details

def render_form():
  _init_ai_settings()

  # Show the full form before the first list, while editing, or when the last title was invalid.
  has_questions = bool(st.session_state.get("questions"))
  show_form = st.session_state.get("editing_role", True) or not has_questions
  job_details = None
  if show_form:
    job_details = render_role_form()
    if has_questions:
      st.sidebar.button("Cancel", type="tertiary", key="cancel_edit_role", on_click=_stop_editing_role)
  else:
    render_role_summary()

  render_ai_settings()

  st.sidebar.caption(":material/info: Questions are AI-generated. Double-check facts before your interview.")
  return job_details
