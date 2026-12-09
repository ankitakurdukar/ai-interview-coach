import streamlit as st

from ui.ai_settings import LEVEL_LABELS, MODEL_LABELS, PROMPT_TYPE_LABELS

def render_usage_panel():
  """Token usage, cost and time for every request in this session, newest first."""
  usage_log = st.session_state.get("usage_log", [])
  if not usage_log:
    # Always visible on this page, so it's clear where usage will show up.
    with st.expander("**Usage** · no requests yet", icon=":material/data_usage:"):
      st.caption("Token usage, cost and time appear here after your first request in this session.")
    return

  total_tokens = sum((row["input_tokens"] or 0) + (row["output_tokens"] or 0) for row in usage_log)
  costs = [row["cost"] for row in usage_log if row["cost"] is not None]

  with st.expander(f"**Usage** · {len(usage_log)} request{'s' if len(usage_log) != 1 else ''} · {total_tokens:,} tokens", icon=":material/data_usage:"):
    requests_col, tokens_col, cost_col, time_col = st.columns(4)
    requests_col.metric("Requests", len(usage_log))
    tokens_col.metric("Tokens", f"{total_tokens:,}")
    cost_col.metric("Cost", f"${sum(costs):.4f}" if costs else "n/a")
    time_col.metric("Time", f"{sum(row['seconds'] for row in usage_log):.1f} s")

    # Readable labels in the table; the log itself keeps the raw values.
    # Reasoning and verbosity share one column ("Med / High"), so the table fits without scrolling.
    rows = [{
      "request": row["request"],
      "model": MODEL_LABELS.get(row["model"], row["model"]),
      "prompt_type": PROMPT_TYPE_LABELS.get(row["prompt_type"], row["prompt_type"]),
      "effort_verbosity": f"{LEVEL_LABELS.get(row['reasoning_effort'], row['reasoning_effort'])} / "
                          f"{LEVEL_LABELS.get(row['verbosity'], row['verbosity'])}",
      "input_tokens": row["input_tokens"],
      "output_tokens": row["output_tokens"],
      "reasoning_tokens": row["reasoning_tokens"],
      "cost": row["cost"],
      "seconds": row["seconds"],
    } for row in reversed(usage_log)]
    st.dataframe(rows, hide_index=True, use_container_width=True, column_config={
      "request": "Request",
      "model": "Model",
      "prompt_type": "Technique",
      "effort_verbosity": st.column_config.TextColumn("Reas. / Verb.", help="Reasoning effort / verbosity setting"),
      "input_tokens": st.column_config.NumberColumn("Input", help="Prompt tokens sent to the model"),
      "output_tokens": st.column_config.NumberColumn("Output", help="Tokens the model generated, including reasoning"),
      "reasoning_tokens": st.column_config.NumberColumn("Thinking", help="Reasoning tokens: part of Output, the model's hidden thinking"),
      "cost": st.column_config.NumberColumn("Cost", format="$%.5f"),
      "seconds": st.column_config.NumberColumn("Time", format="%.1f s"),
    })
    st.caption("Compare rows to see how model, technique, reasoning and verbosity change tokens, cost and speed.")
