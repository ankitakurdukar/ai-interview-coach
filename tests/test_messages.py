"""Message lists sent to the model (prompts/messages.py)."""
import pytest

from prompts import messages as chat_messages
from prompts import system_prompts
from prompts.user_prompts import format_role

ANSWERS = [{"number": 1, "question": "Q?", "answer": "A"}]

# (builder, extra args, expected system prompt per technique)
CASES = [
  (chat_messages.build_practice_question_messages, (), {
    "zero_shot (default)": system_prompts.SYSTEM_INTERVIEW_QUESTIONS_PROMPT,
    "few_shot": system_prompts.SYSTEM_INTERVIEW_QUESTIONS_PROMPT_FEW_SHOT,
    "chain_of_thought": system_prompts.SYSTEM_INTERVIEW_QUESTIONS_PROMPT_CHAIN_OF_THOUGHT,
  }),
  (chat_messages.build_interviewer_question_messages, (), {
    "zero_shot (default)": system_prompts.SYSTEM_QUESTIONS_TO_INTERVIEWER_PROMPT,
    "few_shot": system_prompts.SYSTEM_QUESTIONS_TO_INTERVIEWER_PROMPT_FEW_SHOT,
    "chain_of_thought": system_prompts.SYSTEM_QUESTIONS_TO_INTERVIEWER_PROMPT_CHAIN_OF_THOUGHT,
  }),
  (chat_messages.build_evaluation_messages, (ANSWERS,), {
    "zero_shot (default)": system_prompts.SYSTEM_EVALUATE_ANSWERS_PROMPT,
    "few_shot": system_prompts.SYSTEM_EVALUATE_ANSWERS_PROMPT_FEW_SHOT,
    "chain_of_thought": system_prompts.SYSTEM_EVALUATE_ANSWERS_PROMPT_CHAIN_OF_THOUGHT,
  }),
]


@pytest.mark.parametrize("build, extra, expected", CASES, ids=["practice", "interviewer", "evaluation"])
@pytest.mark.parametrize("technique", ["zero_shot (default)", "few_shot", "chain_of_thought"])
def test_each_technique_uses_its_system_prompt(build, extra, expected, technique):
  messages = build("Backend Developer", "Junior", *extra, technique)
  assert [m["role"] for m in messages] == ["system", "user"]
  assert messages[0]["content"] == expected[technique]
  assert messages[1]["content"].startswith(format_role("Backend Developer", "Junior"))


def test_unknown_technique_falls_back_to_zero_shot():
  messages = chat_messages.build_practice_question_messages("Nurse", "Junior", "something_else")
  assert messages[0]["content"] == system_prompts.SYSTEM_INTERVIEW_QUESTIONS_PROMPT


def test_three_tasks_use_three_different_roles():
  # Question writing, interviewer questions and evaluation must not share a system prompt.
  prompts = {build("X", "Junior", *extra, "zero_shot (default)")[0]["content"] for build, extra, _ in CASES}
  assert len(prompts) == 3


# ---------- Load more ----------

def test_load_more_sends_no_assistant_reply_only_the_earlier_questions():
  first = chat_messages.build_practice_question_messages("Backend Developer", "Junior", "few_shot")
  load_more = chat_messages.add_load_more_request(first, ["What is REST?", "What is SQL?"])

  assert [m["role"] for m in load_more] == ["system", "user"]
  assert load_more[0] == first[0]
  assert load_more[1]["content"].startswith(first[1]["content"])
  assert "1. What is REST?\n2. What is SQL?" in load_more[1]["content"]


def test_load_more_does_not_change_the_original_messages():
  first = chat_messages.build_practice_question_messages("Backend Developer", "Junior", "zero_shot (default)")
  original_user = first[1]["content"]
  chat_messages.add_load_more_request(first, ["Q1?"])
  assert first[1]["content"] == original_user


def test_load_more_input_grows_slowly():
  # Regression test for the token finding in the README: only question texts are added.
  first = chat_messages.build_practice_question_messages("Backend Developer", "Junior", "zero_shot (default)")
  questions = [f"Question number {i} about backend development?" for i in range(20)]
  load_more = chat_messages.add_load_more_request(first, questions)
  added = len(load_more[1]["content"]) - len(first[1]["content"])
  assert added < sum(len(q) + 10 for q in questions) + 200
