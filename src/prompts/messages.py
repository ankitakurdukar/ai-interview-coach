from typing import TypedDict

from prompts import system_prompts
from prompts.user_prompts import (
  format_previous_questions, build_evaluate_candidate_answers_prompt,
  build_interview_questions_prompt, build_questions_to_interviewer_prompt,
  build_mock_interview_start_prompt, format_candidate_reply,
)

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

# Mock Interview: Simulates interview like conversation
SYSTEM_MOCK_INTERVIEWER_ROLE_PROMPT = system_prompts.SYSTEM_MOCK_INTERVIEW_PROMPT
SYSTEM_MOCK_INTERVIEWER_ROLE_PROMPT_FEW_SHOT = system_prompts.SYSTEM_MOCK_INTERVIEW_PROMPT_FEW_SHOT
SYSTEM_MOCK_INTERVIEWER_ROLE_PROMPT_CHAIN_OF_THOUGHT = system_prompts.SYSTEM_MOCK_INTERVIEW_PROMPT_CHAIN_OF_THOUGHT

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

def add_load_more_request(messages: list[ChatMessage], previous_questions: list[str]) -> list[ChatMessage]:
  """A fresh request for 5 new questions: the first request's messages, with the questions the user
  already has added to the user message. No assistant reply is sent, so input stays small
  (about 20 tokens per earlier question instead of the full answers)."""
  *rest, user_message = messages
  content = f"{user_message['content']}\n\n{format_previous_questions(previous_questions)}"
  return rest + [{"role": "user", "content": content}]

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

MOCK_INTERVIEW_SYSTEM_PROMPTS = {
  "few_shot": SYSTEM_MOCK_INTERVIEWER_ROLE_PROMPT_FEW_SHOT,
  "chain_of_thought": SYSTEM_MOCK_INTERVIEWER_ROLE_PROMPT_CHAIN_OF_THOUGHT,
}

def build_mock_interview_messages(job_title, seniority, prompt_type, transcript) -> list[ChatMessage]:
  """The whole interview so far as a real chat, because the API has no memory between requests:
  the interviewer's turns as "assistant" messages, the candidate's answers as "user" messages.

  transcript: [{"role": "interviewer" | "candidate", "text": str, "local": bool}, ...]
  Turns marked "local" were written by the app (e.g. the closing message), not the model, so they're not sent.
  """
  system_prompt = MOCK_INTERVIEW_SYSTEM_PROMPTS.get(prompt_type, SYSTEM_MOCK_INTERVIEWER_ROLE_PROMPT)
  messages = [
    {"role": "system", "content": system_prompt},
    {"role": "user", "content": build_mock_interview_start_prompt(job_title, seniority)},
  ]
  for turn in transcript:
    if turn.get("local"):
      continue
    if turn["role"] == "interviewer":
      messages.append({"role": "assistant", "content": turn["text"]})
    else:
      messages.append({"role": "user", "content": format_candidate_reply(turn["text"])})
  return messages
