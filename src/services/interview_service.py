from schemas import (
  QuestionsToCandidateList, QuestionsToCandidateListWithReasoning,
  QuestionsToInterviewerList, QuestionsToInterviewerListWithReasoning,
  AnswerEvaluationList, AnswerEvaluationListWithReasoning,
  MockInterviewTurn, MockInterviewTurnWithReasoning,
)
import time

import streamlit as st

from services.llm_client import get_client
from services.usage_tracker import record_usage

def _request_structured_response(messages, response_format, label, settings=None):
  # active_settings = the AI settings this question list was created with (frozen on submit),
  # so "Load more" keeps using the same model and settings. The mock interview passes its own
  # frozen settings instead, so the two pages never overwrite each other's.
  settings = settings or st.session_state.active_settings
  started = time.perf_counter()
  response = get_client().chat.completions.parse(
    model=settings["model"],
    messages=messages,
    response_format=response_format,
    extra_body={
      "reasoning": {"effort": settings["reasoning_effort"]},
      "verbosity": settings["verbosity"],
      # Only use providers that support all parameters above, including structured output.
      "provider": {"require_parameters": True},
    },
  )
  record_usage(label, response, settings, time.perf_counter() - started)
  return response

def _uses_chain_of_thought(settings=None):
  return (settings or st.session_state.active_settings)["prompt_type"] == "chain_of_thought"

def _questions_label(messages, kind):
  # The first request has only the system and user message; "Load more" continues the conversation.
  return f"{kind} questions" if len(messages) <= 2 else f"More {kind.lower()} questions"

def _parse(response, error_message):
  parsed = response.choices[0].message.parsed
  if parsed is None:
    raise ValueError(error_message)
  return parsed

def generate_practice_questions(messages):
  """Returns the parsed result: .questions, plus .reasoning for chain-of-thought."""
  schema = QuestionsToCandidateListWithReasoning if _uses_chain_of_thought() else QuestionsToCandidateList
  return _parse(_request_structured_response(messages, schema, _questions_label(messages, "Practice")),
                "Failed to generate interview questions")

def generate_mock_interview_turn(messages, settings):
  """The interviewer's next turn. Returns the parsed result: .message, plus .reasoning for chain-of-thought.
  settings: the interview's own frozen AI settings."""
  schema = MockInterviewTurnWithReasoning if _uses_chain_of_thought(settings) else MockInterviewTurn
  label = "Mock interview start" if len(messages) <= 2 else "Mock interview turn"
  return _parse(_request_structured_response(messages, schema, label, settings),
                "Failed to generate the interviewer's next turn")

def generate_interviewer_questions(messages):
  """Returns the parsed result: .questions, plus .reasoning for chain-of-thought."""
  schema = QuestionsToInterviewerListWithReasoning if _uses_chain_of_thought() else QuestionsToInterviewerList
  return _parse(_request_structured_response(messages, schema, _questions_label(messages, "Interviewer")),
                "Failed to generate questions to interviewer")

def evaluate_candidate_answers(messages, settings=None):
  """Returns the parsed result: .evaluation, plus .reasoning for chain-of-thought.
  settings: optional frozen AI settings (the mock interview passes its own)."""
  schema = AnswerEvaluationListWithReasoning if _uses_chain_of_thought(settings) else AnswerEvaluationList
  return _parse(_request_structured_response(messages, schema, "Answer evaluation", settings),
                "Failed to generate evaluation for candidate answers")
