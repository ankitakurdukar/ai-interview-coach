"""Shared test setup.

Safety first: unless a test is marked `live`, the real API client is replaced by one that
fails loudly, so no test can spend money or depend on your .env file by accident.
"""
import json
from pathlib import Path

import pytest
import streamlit as st

import config
import services.interview_service as interview_service
from tests.fakes import FakeClient
import logging

DATA_DIR = Path(__file__).parent / "data"

logging.getLogger("streamlit.runtime.scriptrunner_utils.script_run_context").setLevel(logging.ERROR)

def load_data(name):
  """Load a test data file from tests/data/."""
  return json.loads((DATA_DIR / name).read_text(encoding="utf-8"))


def _no_real_api(*args, **kwargs):
  raise RuntimeError("A test tried to call the real API. Use the fake_llm fixture or mark the test as live.")


@pytest.fixture(autouse=True)
def isolate(request, monkeypatch):
  """Runs around every test: clean session state; no real API calls and a fake key outside live tests."""
  st.session_state.clear()
  if "live" not in request.keywords:
    monkeypatch.setattr(interview_service, "get_client", _no_real_api)
    monkeypatch.setattr(config, "OPENROUTER_API_KEY", "test-key")
  yield
  st.session_state.clear()


@pytest.fixture
def fake_llm(monkeypatch):
  """A FakeClient used by the app instead of the real one. Inspect fake_llm.calls in your test."""
  fake = FakeClient()
  monkeypatch.setattr(interview_service, "get_client", lambda: fake)
  return fake


@pytest.fixture
def active_settings():
  """Sets the AI settings a question list is created with, as the app does on submit."""
  def _set(**overrides):
    settings = {"model": config.MODELS[0], "prompt_type": "zero_shot (default)",
                "reasoning_effort": "medium", "verbosity": "medium", **overrides}
    st.session_state.active_settings = settings
    return settings
  return _set
