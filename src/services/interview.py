from schema import (
  QuestionsToCandidateList, QuestionsToCandidateListWithReasoning,
  QuestionsToInterviewerList, QuestionsToInterviewerListWithReasoning,
  AnswerEvaluationList, AnswerEvaluationListWithReasoning,
)
from services.llm_client import get_client
import streamlit as st

def get_completion(messages, response_format):
  # active_settings = the AI settings this question list was created with (frozen on submit),
  # so "Load more" keeps using the same model and settings.
  settings = st.session_state.active_settings
  response= get_client().chat.completions.parse(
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
  return response

def _uses_chain_of_thought():
  return st.session_state.active_settings["prompt_type"] == "chain_of_thought"

def _parse(response, error_message):
  parsed = response.choices[0].message.parsed
  if parsed is None:
    raise ValueError(error_message)
  return parsed

def get_interview_questions(messages):
  """Returns the parsed result: .questions, plus .reasoning for chain-of-thought."""
  schema = QuestionsToCandidateListWithReasoning if _uses_chain_of_thought() else QuestionsToCandidateList
  return _parse(get_completion(messages, schema), "Failed to generate interview questions")

def get_questions_to_interviewer(messages):
  """Returns the parsed result: .questions, plus .reasoning for chain-of-thought."""
  schema = QuestionsToInterviewerListWithReasoning if _uses_chain_of_thought() else QuestionsToInterviewerList
  return _parse(get_completion(messages, schema), "Failed to generate questions to interviewer")

def evaluate_candidate_answers(messages):
  """Returns the parsed result: .evaluation, plus .reasoning for chain-of-thought."""
  schema = AnswerEvaluationListWithReasoning if _uses_chain_of_thought() else AnswerEvaluationList
  return _parse(get_completion(messages, schema), "Failed to generate evaluation for candidate answers")

def save_evaluation_results():
  """Save the evaluation results in session state, so they can be displayed in a popup."""
  st.write(st.session_state.evaluation_results)