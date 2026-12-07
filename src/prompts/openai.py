from prompts import system as system_prompts
from prompts.user import build_interview_questions_prompt, LOAD_MORE_QUESTIONS_PROMPT
from schema import OpenAICompletionsMessage, QuestionnaireList

SYSTEM_INTERVIEW_QUESTIONS_PROMPT = system_prompts.SYSTEM_INTERVIEW_QUESTIONS_PROMPT
SYSTEM_INTERVIEW_QUESTIONS_PROMPT_FEW_SHOT = system_prompts.SYSTEM_INTERVIEW_QUESTIONS_PROMPT_FEW_SHOT
SYSTEM_INTERVIEW_QUESTIONS_PROMPT_CHAIN_OF_THOUGHT = system_prompts.SYSTEM_INTERVIEW_QUESTIONS_PROMPT_CHAIN_OF_THOUGHT

def get_interview_questions_completion_messages(job_title, seniority) -> list[OpenAICompletionsMessage]:
  return [
    {"role": "system", "content": SYSTEM_INTERVIEW_QUESTIONS_PROMPT},
    {"role": "user", "content": build_interview_questions_prompt(job_title, seniority)},
  ]

def interview_questions_completion_messages_few_shot(job_title, seniority) -> list[OpenAICompletionsMessage]:
  return [
    {"role": "system", "content": SYSTEM_INTERVIEW_QUESTIONS_PROMPT_FEW_SHOT},
    {"role": "user", "content": build_interview_questions_prompt(job_title, seniority)},
  ]

def interview_questions_completion_messages_chain_of_thought(job_title, seniority) -> list[OpenAICompletionsMessage]:
  return [
    {"role": "system", "content": SYSTEM_INTERVIEW_QUESTIONS_PROMPT_CHAIN_OF_THOUGHT},
    {"role": "user", "content": build_interview_questions_prompt(job_title, seniority)},
  ]

def add_assistant_reply(messages: list[OpenAICompletionsMessage], questions) -> list[OpenAICompletionsMessage]:
  """Add the questions the model returned, so it remembers them in the next request."""
  reply = QuestionnaireList(questions=questions).model_dump_json()
  return messages + [{"role": "assistant", "content": reply}]

def generate_more_questions_prompt(messages: list[OpenAICompletionsMessage]) -> list[OpenAICompletionsMessage]:
  return messages + [{"role": "user", "content": LOAD_MORE_QUESTIONS_PROMPT}]
