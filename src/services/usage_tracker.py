import streamlit as st

def record_usage(label, response, settings, seconds):
  """Add one row to the usage log: what was asked, with which settings, and what it cost."""
  usage = response.usage  # token counts the API returns with every response
  details = getattr(usage, "completion_tokens_details", None)
  st.session_state.setdefault("usage_log", []).append({
    "request": label,
    "model": settings["model"],
    "prompt_type": settings["prompt_type"],
    "reasoning_effort": settings["reasoning_effort"],
    "verbosity": settings["verbosity"],
    "input_tokens": getattr(usage, "prompt_tokens", None),
    "output_tokens": getattr(usage, "completion_tokens", None),
    # Reasoning tokens are part of the output tokens: thinking the model did before answering.
    "reasoning_tokens": getattr(details, "reasoning_tokens", None),
    # OpenRouter adds the cost in USD. It isn't a standard OpenAI field, so it may be missing.
    "cost": getattr(usage, "cost", None),
    "seconds": round(seconds, 1),
  })
