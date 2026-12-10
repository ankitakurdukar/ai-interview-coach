"""End-to-end UI flows with Streamlit's AppTest: the real app, no browser, a fake LLM.

AppTest runs src/app.py like `streamlit run` would and lets the test click buttons and fill inputs.
"""
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import config
import schemas

APP = str(Path(__file__).parent.parent / "src" / "app.py")


def button(at, label):
  return next(b for b in at.button if b.label == label)


def start_app():
  at = AppTest.from_file(APP, default_timeout=10).run()
  button(at, "Start practicing").click().run()
  return at


def submit_role(at, job_title="Backend Developer", mode="Questions to practice"):
  at.text_input[0].input(job_title)
  button(at, mode).click().run()
  return at


def expander_labels(at):
  return [e.label for e in at.expander]


# ---------- Start ----------

def test_missing_api_key_stops_the_app(monkeypatch):
  monkeypatch.setattr(config, "OPENROUTER_API_KEY", None)
  at = AppTest.from_file(APP).run()
  assert "Missing OPENROUTER_API_KEY" in at.error[0].value
  assert not at.button  # nothing else is drawn


def test_home_page_leads_to_the_questions_page(fake_llm):
  at = start_app()
  assert not at.exception
  assert at.text_input[0].label == "Job title"
  assert not fake_llm.calls  # nothing is generated before the user submits


# ---------- Practice mode ----------

def test_submitting_a_role_shows_5_questions(fake_llm):
  at = submit_role(start_app())
  assert not at.exception
  assert len(at.session_state.questions) == 5
  assert any(label.startswith("**Q1.**") for label in expander_labels(at))
  assert "Job title: Backend Developer" in fake_llm.last_user_prompt


def test_load_more_adds_5_new_questions_and_sends_the_earlier_ones(fake_llm):
  at = submit_role(start_app())
  button(at, "Load 5 more questions").click().run()

  assert len(at.session_state.questions) == 10
  assert at.session_state.new_batch_start == 5
  # The second request lists the 5 earlier questions instead of resending the full replies.
  assert "<previous_questions>" in fake_llm.last_user_prompt
  assert "5. Practice question 5?" in fake_llm.last_user_prompt
  # The newest batch gets a "New" badge.
  assert any("New" in label for label in expander_labels(at) if label.startswith("**Q6.**"))


def test_load_more_stops_at_the_maximum(fake_llm, monkeypatch):
  # questions_page does "from config import MAX_QUESTIONS", so patch its own copy.
  import ui.questions_page
  monkeypatch.setattr(ui.questions_page, "MAX_QUESTIONS", 10)
  at = submit_role(start_app())
  button(at, "Load 5 more questions").click().run()
  assert len(at.session_state.questions) == 10
  assert not [b for b in at.button if b.label == "Load 5 more questions"]
  assert any("maximum of 10 questions" in c.value for c in at.caption)


def test_evaluate_without_answers_asks_for_one(fake_llm):
  at = submit_role(start_app())
  calls_before = len(fake_llm.calls)
  button(at, "Evaluate answers").click().run()
  assert "Answer at least one question first." in [w.value for w in at.warning]
  assert len(fake_llm.calls) == calls_before  # no API call for nothing


def test_evaluate_sends_only_filled_in_answers(fake_llm):
  at = submit_role(start_app())
  list_id = at.session_state.list_id
  at.text_area(key=f"answer_{list_id}_2").input("A queue decouples the services.")
  button(at, "Evaluate answers").click().run()

  assert not at.exception
  evaluation_call = fake_llm.last_call
  assert evaluation_call["response_format"] is schemas.AnswerEvaluationList
  user_prompt = fake_llm.last_user_prompt
  assert '<answer number="2">' in user_prompt and '<answer number="1">' not in user_prompt
  assert user_prompt.rstrip().endswith("question numbers: 2.")


# ---------- Other modes and outcomes ----------

def test_interviewer_mode_has_no_answer_boxes_or_evaluate_button(fake_llm):
  at = submit_role(start_app(), mode="Questions to ask the interviewer")
  assert len(at.session_state.questions) == 5
  assert not at.text_area
  assert not [b for b in at.button if b.label == "Evaluate answers"]


def test_invalid_role_shows_the_models_message(fake_llm):
  fake_llm.queued.append(schemas.QuestionsToCandidateList(
    is_valid_role=False, invalid_role_message="That doesn't look like a job title.", questions=[]))
  at = submit_role(start_app(), job_title="asdfghjkl")
  assert at.session_state.questions == []
  assert "That doesn't look like a job title." in [w.value for w in at.warning]


def test_api_error_shows_a_friendly_message(fake_llm):
  fake_llm.error = ConnectionError("network down")
  at = submit_role(start_app())
  assert not at.exception
  assert "Couldn't generate questions" in at.error[0].value
  assert "network down" not in at.error[0].value  # technical details stay in the terminal


def test_chain_of_thought_shows_the_reasoning(fake_llm):
  at = start_app()
  at.session_state.prompt_type = "chain_of_thought"
  at = submit_role(at)
  assert "How the AI reasoned (chain-of-thought)" in expander_labels(at)


def test_changing_settings_after_a_list_shows_the_regenerate_notice(fake_llm):
  at = submit_role(start_app())
  assert not [m for m in at.markdown if "Your AI settings changed" in m.value]

  at.session_state.reasoning_effort = "high"   # as if saved in AI settings
  at.run()
  assert [m for m in at.markdown if "Your AI settings changed" in m.value]

  button(at, "Regenerate questions").click().run()
  assert at.session_state.active_settings["reasoning_effort"] == "high"
  assert fake_llm.last_call["extra_body"]["reasoning"] == {"effort": "high"}


def test_usage_panel_only_when_switched_on(fake_llm):
  at = submit_role(start_app())
  assert not [e for e in at.expander if e.label.startswith("**Usage**")]
  at.toggle(key="show_usage").set_value(True).run()
  assert [e for e in at.expander if e.label.startswith("**Usage**")]
