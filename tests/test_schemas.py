"""Structured output schemas (schemas.py)."""
import pytest
from openai.lib._parsing._completions import type_to_response_format_param

import schemas

RESPONSE_SCHEMAS = [
  schemas.QuestionsToCandidateList, schemas.QuestionsToCandidateListWithReasoning,
  schemas.QuestionsToInterviewerList, schemas.QuestionsToInterviewerListWithReasoning,
  schemas.AnswerEvaluationList, schemas.AnswerEvaluationListWithReasoning,
]


@pytest.mark.parametrize("schema", RESPONSE_SCHEMAS, ids=lambda s: s.__name__)
def test_schema_is_accepted_for_strict_structured_outputs(schema):
  # The same conversion the OpenAI SDK does in chat.completions.parse(). It raises if the
  # schema uses something strict structured outputs don't allow.
  response_format = type_to_response_format_param(schema)
  assert response_format["json_schema"]["strict"] is True


# ---------- Field order is part of the prompt: models write fields in order ----------

@pytest.mark.parametrize("schema", [
  schemas.QuestionsToCandidateList, schemas.QuestionsToCandidateListWithReasoning,
  schemas.QuestionsToInterviewerList, schemas.QuestionsToInterviewerListWithReasoning,
], ids=lambda s: s.__name__)
def test_role_check_comes_first(schema):
  # The model must decide whether the role is real before it writes questions.
  assert list(schema.model_fields)[:2] == ["is_valid_role", "invalid_role_message"]


@pytest.mark.parametrize("schema", [
  schemas.QuestionsToCandidateListWithReasoning, schemas.QuestionsToInterviewerListWithReasoning,
  schemas.AnswerEvaluationListWithReasoning,
], ids=lambda s: s.__name__)
def test_reasoning_comes_before_the_output(schema):
  fields = list(schema.model_fields)
  output_field = "evaluations" if "evaluations" in fields else "questions"
  assert fields.index("reasoning") < fields.index(output_field)


def test_evaluation_comes_before_score():
  fields = list(schemas.AnswerEvaluation.model_fields)
  assert fields.index("evaluation") < fields.index("score")


@pytest.mark.parametrize("schema", [
  schemas.QuestionToCandidate, schemas.QuestionToInterviewer, schemas.AnswerEvaluation,
], ids=lambda s: s.__name__)
def test_output_fields_have_descriptions(schema):
  # Field descriptions are prompts too; "question" is self-explanatory.
  for name, field in schema.model_fields.items():
    if name != "question":
      assert field.description, f"{schema.__name__}.{name} has no description"
