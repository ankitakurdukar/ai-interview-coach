from prompts.system import SYSTEM_PROMPT
import prompts.user as user_prompts
from schema import OpenAICompletionsMessage, QuestionnaireList

def generate_interview_questions_prompt(job_title, seniority) -> list[OpenAICompletionsMessage]:
  return [
    {"role": "system", "content": SYSTEM_PROMPT},
    {"role": "user", "content": user_prompts.build_interview_questions_prompt(job_title, seniority)},
  ]

def add_assistant_reply(messages: list[OpenAICompletionsMessage], questions) -> list[OpenAICompletionsMessage]:
  """Add the questions the model returned, so it remembers them in the next request."""
  reply = QuestionnaireList(questions=questions).model_dump_json()
  return messages + [{"role": "assistant", "content": reply}]

def generate_more_questions_prompt(messages: list[OpenAICompletionsMessage]) -> list[OpenAICompletionsMessage]:
  return messages + [{"role": "user", "content": user_prompts.LOAD_MORE_QUESTIONS_PROMPT}]
