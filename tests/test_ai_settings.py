"""AI settings and their labels (ui/ai_settings.py, config.py)."""
import pytest
import streamlit as st

import config
from ui import ai_settings


def test_every_model_has_a_readable_label():
  assert set(config.MODELS) <= set(ai_settings.MODEL_LABELS)


def test_every_technique_has_a_label():
  assert set(ai_settings.PROMPT_TYPES) == set(ai_settings.PROMPT_TYPE_LABELS)


@pytest.mark.parametrize("levels", [config.REASONING_EFFORTS, config.VERBOSITY_LEVELS])
def test_every_level_has_a_short_label(levels):
  for level in levels:
    assert len(ai_settings.LEVEL_LABELS[level]) <= 4  # two dropdowns must fit side by side


def test_defaults_are_valid_options():
  defaults = ai_settings.DEFAULT_AI_SETTINGS
  assert defaults["model"] in config.MODELS
  assert defaults["prompt_type"] in ai_settings.PROMPT_TYPES
  assert defaults["reasoning_effort"] in config.REASONING_EFFORTS
  assert defaults["verbosity"] in config.VERBOSITY_LEVELS


def test_init_sets_defaults_without_overwriting_choices():
  st.session_state.model = config.MODELS[1]
  ai_settings.init_ai_settings()
  assert st.session_state.model == config.MODELS[1]           # kept
  assert st.session_state.verbosity == "medium"               # default added


def test_describe_ai_settings():
  text = ai_settings.describe_ai_settings({
    "model": "openai/gpt-6-luna", "prompt_type": "chain_of_thought",
    "reasoning_effort": "high", "verbosity": "low",
  })
  assert text == "GPT-6 Luna · Chain-of-thought · Reasoning High · Verbosity Low"
