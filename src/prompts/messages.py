import json
from typing import TypedDict

from prompts import system_prompts
from prompts.user_prompts import LOAD_MORE_QUESTIONS_PROMPT, build_evaluate_candidate_answers_prompt, build_interview_questions_prompt, build_questions_to_interviewer_prompt

class ChatMessage(TypedDict):
  """One message in the conversation sent to the model."""
  role: str
  content: str

SYSTEM_INTERVIEWER_ROLE_PROMPT = system_prompts.SYSTEM_INTERVIEW_QUESTIONS_PROMPT
SYSTEM_INTERVIEWER_ROLE_PROMPT_FEW_SHOT = system_prompts.SYSTEM_INTERVIEW_QUESTIONS_PROMPT_FEW_SHOT
SYSTEM_INTERVIEWER_ROLE_PROMPT_CHAIN_OF_THOUGHT = system_prompts.SYSTEM_INTERVIEW_QUESTIONS_PROMPT_CHAIN_OF_THOUGHT

# Questions to ask the interviewer: career-coach role and its own examples (fields: why_ask, what_to_listen_for).
SYSTEM_COACH_ROLE_PROMPT = system_prompts.SYSTEM_QUESTIONS_TO_INTERVIEWER_PROMPT
SYSTEM_COACH_ROLE_PROMPT_FEW_SHOT = system_prompts.SYSTEM_QUESTIONS_TO_INTERVIEWER_PROMPT_FEW_SHOT
SYSTEM_COACH_ROLE_PROMPT_CHAIN_OF_THOUGHT = system_prompts.SYSTEM_QUESTIONS_TO_INTERVIEWER_PROMPT_CHAIN_OF_THOUGHT

# Evaluating answers: its own judge role, so it never uses the question-writing prompts.
SYSTEM_EVALUATOR_PROMPT = system_prompts.SYSTEM_EVALUATE_ANSWERS_PROMPT
SYSTEM_EVALUATOR_PROMPT_FEW_SHOT = system_prompts.SYSTEM_EVALUATE_ANSWERS_PROMPT_FEW_SHOT
SYSTEM_EVALUATOR_PROMPT_CHAIN_OF_THOUGHT = system_prompts.SYSTEM_EVALUATE_ANSWERS_PROMPT_CHAIN_OF_THOUGHT

def build_practice_question_messages(job_title, seniority, prompt_type) -> list[ChatMessage]:
  if prompt_type == "few_shot":
    return build_practice_question_messages_few_shot(job_title, seniority)
  elif prompt_type == "chain_of_thought":
    return build_practice_question_messages_chain_of_thought(job_title, seniority)
  else:
    return [
      {"role": "system", "content": SYSTEM_INTERVIEWER_ROLE_PROMPT},
      {"role": "user", "content": build_interview_questions_prompt(job_title, seniority)},
    ]


def build_practice_question_messages_few_shot(job_title, seniority) -> list[ChatMessage]:
  return [
    {"role": "system", "content": SYSTEM_INTERVIEWER_ROLE_PROMPT_FEW_SHOT},
    {"role": "user", "content": build_interview_questions_prompt(job_title, seniority)},
  ]

def build_practice_question_messages_chain_of_thought(job_title, seniority) -> list[ChatMessage]:
  return [
    {"role": "system", "content": SYSTEM_INTERVIEWER_ROLE_PROMPT_CHAIN_OF_THOUGHT},
    {"role": "user", "content": build_interview_questions_prompt(job_title, seniority)},
  ]

def build_interviewer_question_messages(job_title, seniority, prompt_type) -> list[ChatMessage]:
  if prompt_type == "few_shot":
    return build_interviewer_question_messages_few_shot(job_title, seniority)
  elif prompt_type == "chain_of_thought":
    return build_interviewer_question_messages_chain_of_thought(job_title, seniority)
  else:
    return [
      {"role": "system", "content": SYSTEM_COACH_ROLE_PROMPT},
      {"role": "user", "content": build_questions_to_interviewer_prompt(job_title, seniority)},
    ]

def build_interviewer_question_messages_few_shot(job_title, seniority) -> list[ChatMessage]:
  return [
    {"role": "system", "content": SYSTEM_COACH_ROLE_PROMPT_FEW_SHOT},
    {"role": "user", "content": build_questions_to_interviewer_prompt(job_title, seniority)},
  ]

def build_interviewer_question_messages_chain_of_thought(job_title, seniority) -> list[ChatMessage]:
  return [
    {"role": "system", "content": SYSTEM_COACH_ROLE_PROMPT_CHAIN_OF_THOUGHT},
    {"role": "user", "content": build_questions_to_interviewer_prompt(job_title, seniority)},
  ]


def add_assistant_reply(messages: list[ChatMessage], questions) -> list[ChatMessage]:
  """Add the questions the model returned, so it remembers them in the next request."""
  reply = json.dumps({"questions": [question.model_dump() for question in questions]})
  return messages + [{"role": "assistant", "content": reply}]

def add_load_more_request(messages: list[ChatMessage]) -> list[ChatMessage]:
  return messages + [{"role": "user", "content": LOAD_MORE_QUESTIONS_PROMPT}]

def build_evaluation_messages(job_title, seniority, answers, prompt_type) -> list[ChatMessage]:
  if prompt_type == "few_shot":
    return build_evaluation_messages_few_shot(job_title, seniority, answers)
  elif prompt_type == "chain_of_thought":
    return build_evaluation_messages_chain_of_thought(job_title, seniority, answers)
  else:
    return [
      {"role": "system", "content": SYSTEM_EVALUATOR_PROMPT},
      {"role": "user", "content": build_evaluate_candidate_answers_prompt(job_title, seniority, answers)},
    ]

def build_evaluation_messages_few_shot(job_title, seniority, answers) -> list[ChatMessage]:
  return [
    {"role": "system", "content": SYSTEM_EVALUATOR_PROMPT_FEW_SHOT},
    {"role": "user", "content": build_evaluate_candidate_answers_prompt(job_title, seniority, answers)},
  ]

def build_evaluation_messages_chain_of_thought(job_title, seniority, answers) -> list[ChatMessage]:
  return [
    {"role": "system", "content": SYSTEM_EVALUATOR_PROMPT_CHAIN_OF_THOUGHT},
    {"role": "user", "content": build_evaluate_candidate_answers_prompt(job_title, seniority, answers)},
  ]
