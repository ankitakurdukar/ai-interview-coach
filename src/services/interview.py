from schema import QuestionsToCandidateList, QuestionsToInterviewerList
from services.llm_client import get_client
import config

def get_completion(messages, response_format):
  response= get_client().chat.completions.parse(
    model= config.OPENAI_MODEL_NAME,
    messages=messages,
    response_format=response_format
  )
  return response

def get_interview_questions(messages):
  response = get_completion(messages, QuestionsToCandidateList)
  parsed = response.choices[0].message.parsed
  if parsed is None:
    raise ValueError("Failed to generate interview questions")
  return parsed.questions

def get_questions_to_interviewer(messages):
  response = get_completion(messages, QuestionsToInterviewerList)
  parsed = response.choices[0].message.parsed
  if parsed is None:
    raise ValueError("Failed to generate questions to interviewer")
  return parsed.questions