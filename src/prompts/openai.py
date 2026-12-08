from prompts import system as system_prompts
from prompts.user import build_interview_questions_prompt, LOAD_MORE_QUESTIONS_PROMPT, build_questions_to_interviewer_prompt
from schema import OpenAICompletionsMessage, QuestionsToCandidateList, QuestionsToInterviewerList

SYSTEM_INTERVIEWER_ROLE_PROMPT = system_prompts.SYSTEM_INTERVIEW_QUESTIONS_PROMPT
SYSTEM_INTERVIEWER_ROLE_PROMPT_FEW_SHOT = system_prompts.SYSTEM_INTERVIEW_QUESTIONS_PROMPT_FEW_SHOT
SYSTEM_INTERVIEWER_ROLE_PROMPT_CHAIN_OF_THOUGHT = system_prompts.SYSTEM_INTERVIEW_QUESTIONS_PROMPT_CHAIN_OF_THOUGHT

# Questions to ask the interviewer: career-coach role and its own examples (fields: why_ask, what_to_listen_for).
SYSTEM_COACH_ROLE_PROMPT = system_prompts.SYSTEM_QUESTIONS_TO_INTERVIEWER_PROMPT
SYSTEM_COACH_ROLE_PROMPT_FEW_SHOT = system_prompts.SYSTEM_QUESTIONS_TO_INTERVIEWER_PROMPT_FEW_SHOT
SYSTEM_COACH_ROLE_PROMPT_CHAIN_OF_THOUGHT = system_prompts.SYSTEM_QUESTIONS_TO_INTERVIEWER_PROMPT_CHAIN_OF_THOUGHT

def get_interview_questions_completion_messages(job_title, seniority, prompt_type) -> list[OpenAICompletionsMessage]:
  if prompt_type == "few_shot":
    return get_interview_questions_completion_messages_few_shot(job_title, seniority)
  elif prompt_type == "chain_of_thought":
    return get_interview_questions_completion_messages_chain_of_thought(job_title, seniority)
  else:
      return [
        {"role": "system", "content": SYSTEM_INTERVIEWER_ROLE_PROMPT},
        {"role": "user", "content": build_interview_questions_prompt(job_title, seniority)},
      ]


def get_interview_questions_completion_messages_few_shot(job_title, seniority) -> list[OpenAICompletionsMessage]:
  return [
    {"role": "system", "content": SYSTEM_INTERVIEWER_ROLE_PROMPT_FEW_SHOT},
    {"role": "user", "content": build_interview_questions_prompt(job_title, seniority)},
  ]

def get_interview_questions_completion_messages_chain_of_thought(job_title, seniority) -> list[OpenAICompletionsMessage]:
  return [
    {"role": "system", "content": SYSTEM_INTERVIEWER_ROLE_PROMPT_CHAIN_OF_THOUGHT},
    {"role": "user", "content": build_interview_questions_prompt(job_title, seniority)},
  ]

def get_questions_to_interviewer_completion_messages(job_title, seniority, prompt_type) -> list[OpenAICompletionsMessage]:
  if prompt_type == "few_shot":
    return get_questions_to_interviewer_completion_messages_few_shot(job_title, seniority)
  elif prompt_type == "chain_of_thought":
    return get_questions_to_interviewer_completion_messages_chain_of_thought(job_title, seniority)
  else:
    return [
      {"role": "system", "content": SYSTEM_COACH_ROLE_PROMPT},
      {"role": "user", "content": build_questions_to_interviewer_prompt(job_title, seniority)},
    ]

def get_questions_to_interviewer_completion_messages_few_shot(job_title, seniority) -> list[OpenAICompletionsMessage]:
  return [
    {"role": "system", "content": SYSTEM_COACH_ROLE_PROMPT_FEW_SHOT},
    {"role": "user", "content": build_questions_to_interviewer_prompt(job_title, seniority)},
  ]

def get_questions_to_interviewer_completion_messages_chain_of_thought(job_title, seniority) -> list[OpenAICompletionsMessage]:
  return [
    {"role": "system", "content": SYSTEM_COACH_ROLE_PROMPT_CHAIN_OF_THOUGHT},
    {"role": "user", "content": build_questions_to_interviewer_prompt(job_title, seniority)},
  ]


def add_assistant_reply_to_candidate(messages: list[OpenAICompletionsMessage], questions) -> list[OpenAICompletionsMessage]:
  """Add the questions the model returned, so it remembers them in the next request."""
  reply = QuestionsToCandidateList(questions=questions).model_dump_json()
  return messages + [{"role": "assistant", "content": reply}]

def add_assistant_reply_to_interviewer(messages: list[OpenAICompletionsMessage], questions) -> list[OpenAICompletionsMessage]:
  """Add the questions the model returned, so it remembers them in the next request."""
  reply = QuestionsToInterviewerList(questions=questions).model_dump_json()
  return messages + [{"role": "assistant", "content": reply}]

def generate_more_questions_prompt(messages: list[OpenAICompletionsMessage]) -> list[OpenAICompletionsMessage]:
  return messages + [{"role": "user", "content": LOAD_MORE_QUESTIONS_PROMPT}]
