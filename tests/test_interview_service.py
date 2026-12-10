"""The service layer with a fake client (services/interview_service.py, services/usage_tracker.py)."""
import pytest
import streamlit as st

import config
import schemas
from prompts import messages as chat_messages
from services.interview_service import (
  evaluate_candidate_answers, generate_interviewer_questions, generate_practice_questions,
)

ANSWERS = [{"number": 1, "question": "Q1?", "answer": "A1"}, {"number": 2, "question": "Q2?", "answer": "A2"}]


def practice_messages(technique="zero_shot (default)"):
  return chat_messages.build_practice_question_messages("Backend Developer", "Junior", technique)


# ---------- What is sent to the API ----------

def test_request_uses_the_frozen_settings(fake_llm, active_settings):
  active_settings(model=config.MODELS[2], reasoning_effort="high", verbosity="low")
  generate_practice_questions(practice_messages())

  call = fake_llm.last_call
  assert call["model"] == config.MODELS[2]
  assert call["extra_body"]["reasoning"] == {"effort": "high"}
  assert call["extra_body"]["verbosity"] == "low"
  # Only providers that support every parameter, so settings are never silently ignored.
  assert call["extra_body"]["provider"] == {"require_parameters": True}


@pytest.mark.parametrize("technique, practice_schema, interviewer_schema, evaluation_schema", [
  ("zero_shot (default)", schemas.QuestionsToCandidateList, schemas.QuestionsToInterviewerList,
   schemas.AnswerEvaluationList),
  ("few_shot", schemas.QuestionsToCandidateList, schemas.QuestionsToInterviewerList,
   schemas.AnswerEvaluationList),
  ("chain_of_thought", schemas.QuestionsToCandidateListWithReasoning,
   schemas.QuestionsToInterviewerListWithReasoning, schemas.AnswerEvaluationListWithReasoning),
])
def test_chain_of_thought_uses_the_schemas_with_reasoning(
    fake_llm, active_settings, technique, practice_schema, interviewer_schema, evaluation_schema):
  active_settings(prompt_type=technique)

  generate_practice_questions(practice_messages(technique))
  assert fake_llm.last_call["response_format"] is practice_schema

  generate_interviewer_questions(
    chat_messages.build_interviewer_question_messages("Backend Developer", "Junior", technique))
  assert fake_llm.last_call["response_format"] is interviewer_schema

  evaluate_candidate_answers(chat_messages.build_evaluation_messages("Backend Developer", "Junior", ANSWERS, technique))
  assert fake_llm.last_call["response_format"] is evaluation_schema


def test_chain_of_thought_result_contains_reasoning(fake_llm, active_settings):
  active_settings(prompt_type="chain_of_thought")
  result = generate_practice_questions(practice_messages("chain_of_thought"))
  assert result.reasoning
  assert len(result.questions) == 5


# ---------- Results and errors ----------

def test_evaluation_returns_one_result_per_answer(fake_llm, active_settings):
  active_settings()
  messages = chat_messages.build_evaluation_messages("Backend Developer", "Junior", ANSWERS, "zero_shot (default)")
  result = evaluate_candidate_answers(messages)
  assert [e.question_number for e in result.evaluations] == [1, 2]


def test_empty_parse_result_raises(fake_llm, active_settings):
  # The SDK returns parsed=None e.g. when the model refuses; the app must not crash on None later.
  active_settings()
  fake_llm.queued.append(None)
  with pytest.raises(ValueError, match="Failed to generate interview questions"):
    generate_practice_questions(practice_messages())


def test_api_errors_are_passed_on(fake_llm, active_settings):
  # The page catches these and shows a friendly message (tested in test_app_flow.py).
  active_settings()
  fake_llm.error = ConnectionError("network down")
  with pytest.raises(ConnectionError):
    generate_practice_questions(practice_messages())


# ---------- Usage tracking ----------

def test_every_request_is_recorded_in_the_usage_log(fake_llm, active_settings):
  settings = active_settings(reasoning_effort="low")
  generate_practice_questions(practice_messages())

  [row] = st.session_state.usage_log
  assert row["request"] == "Practice questions"
  assert row["model"] == settings["model"]
  assert row["reasoning_effort"] == "low"
  assert (row["input_tokens"], row["output_tokens"], row["reasoning_tokens"]) == (100, 200, 50)
  assert row["cost"] == 0.001
  assert row["seconds"] >= 0


def test_usage_log_handles_missing_usage_fields(fake_llm, active_settings):
  # Not every provider returns cost or reasoning tokens; the log must store None, not crash.
  active_settings()
  fake_llm.usage = None
  generate_practice_questions(practice_messages())
  row = st.session_state.usage_log[0]
  assert row["input_tokens"] is None and row["cost"] is None and row["reasoning_tokens"] is None


def test_evaluation_is_labelled_in_the_usage_log(fake_llm, active_settings):
  active_settings()
  evaluate_candidate_answers(chat_messages.build_evaluation_messages("X", "Junior", ANSWERS, "zero_shot (default)"))
  assert st.session_state.usage_log[0]["request"] == "Answer evaluation"


@pytest.mark.xfail(strict=True, reason=(
  "Known bug: _questions_label detects Load more by counting messages, but since Load more sends "
  "a fresh [system, user] request every call is labelled 'Practice questions'. Remove this marker once fixed."))
def test_load_more_is_labelled_in_the_usage_log(fake_llm, active_settings):
  active_settings()
  first = practice_messages()
  generate_practice_questions(first)
  generate_practice_questions(chat_messages.add_load_more_request(first, ["Practice question 1?"]))
  assert [row["request"] for row in st.session_state.usage_log] == ["Practice questions", "More practice questions"]
