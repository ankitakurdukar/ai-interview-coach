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
LEVEL_LABELS = {"low": "Low", "medium": "Med", "high": "High"}  # short, so two dropdowns fit side by side

DEFAULT_AI_SETTINGS = {
  "prompt_type": PROMPT_TYPES[0],
  "model": config.MODELS[0],
  "reasoning_effort": "medium",
  "verbosity": "medium",
}

def describe_ai_settings(settings):
  """Short text such as "GPT-6 Luna · Zero-shot · Reasoning Med · Verbosity Med"."""
  return (f"{MODEL_LABELS.get(settings['model'], settings['model'])} · "
          f"{PROMPT_TYPE_LABELS[settings['prompt_type']]} · "
          f"Reasoning {LEVEL_LABELS[settings['reasoning_effort']]} · "
          f"Verbosity {LEVEL_LABELS[settings['verbosity']]}")

def current_ai_settings():
  """The saved AI settings (what the next new list will use)."""
  return {name: st.session_state[name] for name in DEFAULT_AI_SETTINGS}

def init_ai_settings():
  """Set the defaults once. Call before anything reads the AI settings."""
  for name, value in DEFAULT_AI_SETTINGS.items():
    if name not in st.session_state:
      st.session_state[name] = value

def _save_ai_settings():
  """Runs when Save is clicked, before the app reruns: apply the drafts, close the expander, confirm."""
  for name in DEFAULT_AI_SETTINGS:
    st.session_state[name] = st.session_state[f"draft_{name}"]
  # A new key makes Streamlit draw a new expander, which starts closed.
  st.session_state.ai_settings_version = st.session_state.get("ai_settings_version", 0) + 1
  st.toast("AI settings saved", icon=":material/check_circle:")

def render_ai_settings():
  """Compact AI settings: one expander, dropdowns only, applied when Save is clicked."""
  # No on_change="rerun": opening it must not rerun the app, because a rerun stops a request that is
  # still running (questions or evaluation). Save closes it by changing the key (see _save_ai_settings).
  with st.sidebar.expander("**AI settings**", icon=":material/tune:",
                           key=f"ai_settings_{st.session_state.get('ai_settings_version', 0)}"):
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
