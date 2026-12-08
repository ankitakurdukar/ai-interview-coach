from typing import TypedDict

from pydantic import BaseModel, Field
from prompts import fields as fieldPrompts

class QuestionToCandidate (BaseModel):
  question: str
  answer: str = Field(description=fieldPrompts.ANSWER_FORMAT)
  example: str = Field(description=fieldPrompts.EXAMPLE_FORMAT)
  detailed_explanation: str = Field(description=fieldPrompts.DETAILED_EXPLANATION_FORMAT)

class QuestionToInterviewer(BaseModel):
  question: str
  why_ask: str = Field(description=fieldPrompts.WHY_ASK_FORMAT)
  what_to_listen_for: str = Field(description=fieldPrompts.WHAT_TO_LISTEN_FOR_FORMAT)
# The model first checks the job title. These fields come first in every question list,
# so the model decides before writing questions (fields are generated in order).
class RoleCheck(BaseModel):
  is_valid_role: bool = Field(description=fieldPrompts.IS_VALID_ROLE_FORMAT)
  invalid_role_message: str = Field(description=fieldPrompts.INVALID_ROLE_MESSAGE_FORMAT)

class QuestionsToCandidateList(RoleCheck):
  questions: list[QuestionToCandidate]

class QuestionsToInterviewerList(RoleCheck):
  questions: list[QuestionToInterviewer]

# Chain-of-thought versions: "reasoning" comes first, so the model writes its analysis
# before the questions (fields are generated in order).
class QuestionsToCandidateListWithReasoning(RoleCheck):
  reasoning: str = Field(description=fieldPrompts.REASONING_FORMAT)
  questions: list[QuestionToCandidate]

class QuestionsToInterviewerListWithReasoning(RoleCheck):
  reasoning: str = Field(description=fieldPrompts.REASONING_FORMAT)
  questions: list[QuestionToInterviewer]

class OpenAICompletionsMessage(TypedDict):
  role: str
  content: str

class AnswerEvaluation (BaseModel):
  # The model returns only the question number, not the question or answer text:
  # the popup shows the user's own question and answer, so the model can't rephrase them.
  question_number: int = Field(description=fieldPrompts.QUESTION_NUMBER_FORMAT)
  # Evaluation comes before score, so the model explains first and then scores.
  evaluation: str = Field(description=fieldPrompts.EVALUATION_FORMAT)
  score: int = Field(description=fieldPrompts.SCORE_FORMAT)

class AnswerEvaluationList(BaseModel):
  evaluations: list[AnswerEvaluation]

class AnswerEvaluationListWithReasoning(BaseModel):
  reasoning: str = Field(description=fieldPrompts.EVALUATION_REASONING_FORMAT)
  evaluations: list[AnswerEvaluation]
