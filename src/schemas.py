from pydantic import BaseModel, Field
from prompts import field_descriptions

class QuestionToCandidate(BaseModel):
  question: str
  answer: str = Field(description=field_descriptions.ANSWER_FORMAT)
  example: str = Field(description=field_descriptions.EXAMPLE_FORMAT)
  detailed_explanation: str = Field(description=field_descriptions.DETAILED_EXPLANATION_FORMAT)

class QuestionToInterviewer(BaseModel):
  question: str
  why_ask: str = Field(description=field_descriptions.WHY_ASK_FORMAT)
  what_to_listen_for: str = Field(description=field_descriptions.WHAT_TO_LISTEN_FOR_FORMAT)
# The model first checks the job title. These fields come first in every question list,
# so the model decides before writing questions (fields are generated in order).
class RoleCheck(BaseModel):
  is_valid_role: bool = Field(description=field_descriptions.IS_VALID_ROLE_FORMAT)
  invalid_role_message: str = Field(description=field_descriptions.INVALID_ROLE_MESSAGE_FORMAT)

class QuestionsToCandidateList(RoleCheck):
  questions: list[QuestionToCandidate]

class QuestionsToInterviewerList(RoleCheck):
  questions: list[QuestionToInterviewer]

# Chain-of-thought versions: "reasoning" comes first, so the model writes its analysis
# before the questions (fields are generated in order).
class QuestionsToCandidateListWithReasoning(RoleCheck):
  reasoning: str = Field(description=field_descriptions.REASONING_FORMAT)
  questions: list[QuestionToCandidate]

class QuestionsToInterviewerListWithReasoning(RoleCheck):
  reasoning: str = Field(description=field_descriptions.REASONING_FORMAT)
  questions: list[QuestionToInterviewer]

class AnswerEvaluation(BaseModel):
  # The model returns only the question number, not the question or answer text:
  # the dialog shows the user's own question and answer, so the model can't rephrase them.
  question_number: int = Field(description=field_descriptions.QUESTION_NUMBER_FORMAT)
  # Evaluation comes before score, so the model explains first and then scores.
  evaluation: str = Field(description=field_descriptions.EVALUATION_FORMAT)
  score: int = Field(description=field_descriptions.SCORE_FORMAT)

class AnswerEvaluationList(BaseModel):
  evaluations: list[AnswerEvaluation]

class AnswerEvaluationListWithReasoning(BaseModel):
  reasoning: str = Field(description=field_descriptions.EVALUATION_REASONING_FORMAT)
  evaluations: list[AnswerEvaluation]



# ---------- Mock interview: one interviewer turn per request ----------
# The role check comes first, like in the question lists; it only matters on the first turn.

class MockInterviewTurn(RoleCheck):
  message: str = Field(description=field_descriptions.INTERVIEWER_MESSAGE_FORMAT)

# Chain-of-thought version: the interviewer's private notes come first, then the message.
class MockInterviewTurnWithReasoning(RoleCheck):
  reasoning: str = Field(description=field_descriptions.INTERVIEW_REASONING_FORMAT)
  message: str = Field(description=field_descriptions.INTERVIEWER_MESSAGE_FORMAT)
