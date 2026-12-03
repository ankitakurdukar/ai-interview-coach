from prompts.system import SYSTEM_PROMPT
from prompts.user import build_user_prompt
from schema import QuestionnaireList
from services.llm_client import get_client
import config


def get_interview_questions(job_title, seniority):
  response= get_client().chat.completions.parse(
    model= config.OPENAI_MODEL_NAME,
    messages=[
      {"role":"system", "content": SYSTEM_PROMPT},
      {"role":"user", "content": build_user_prompt(job_title, seniority)}
    ],
    response_format=QuestionnaireList
  )
  parsed = response.choices[0].message.parsed
  if parsed is None:
    raise ValueError("Failed to generate interview questions")
  return parsed.questions