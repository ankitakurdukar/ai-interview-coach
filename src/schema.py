from typing import TypedDict

from pydantic import BaseModel, Field
from prompts import fields as fieldPrompts

class Questionnaire (BaseModel):
  question: str
  answer: str = Field(description=fieldPrompts.ANSWER_FORMAT)
  example: str = Field(description=fieldPrompts.EXAMPLE_FORMAT)
  detailed_explanation: str = Field(description=fieldPrompts.DETAILED_EXPLANATION_FORMAT)

class QuestionnaireList(BaseModel):
  questions: list[Questionnaire]

class OpenAICompletionsMessage(TypedDict):
  role: str
  content: str