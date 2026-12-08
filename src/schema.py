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
class QuestionsToCandidateList(BaseModel):
  questions: list[QuestionToCandidate]

class QuestionsToInterviewerList(BaseModel):
  questions: list[QuestionToInterviewer]

# Chain-of-thought versions: "reasoning" comes first, so the model writes its analysis
# before the questions (fields are generated in order).
class QuestionsToCandidateListWithReasoning(BaseModel):
  reasoning: str = Field(description=fieldPrompts.REASONING_FORMAT)
  questions: list[QuestionToCandidate]

class QuestionsToInterviewerListWithReasoning(BaseModel):
  reasoning: str = Field(description=fieldPrompts.REASONING_FORMAT)
  questions: list[QuestionToInterviewer]

class OpenAICompletionsMessage(TypedDict):
  role: str
  content: str

