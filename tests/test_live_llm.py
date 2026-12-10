"""Live tests: real OpenRouter calls with the test data in tests/data/. They COST MONEY (a few cents).

Skipped unless you run them on purpose:
    RUN_LIVE=1 uv run pytest -m live -v

They use the default AI settings and your key from .env. LLM output varies between runs, so these
tests check properties (valid role or not, number of results, score ranges), never exact text.
A failure here is a finding about the model or the prompt, not necessarily a bug in the code.
"""
import os

import pytest

import config
from prompts import messages as chat_messages
from prompts import system_prompts
from services.interview_service import evaluate_candidate_answers, generate_practice_questions
from tests.conftest import load_data

pytestmark = [
  pytest.mark.live,
  pytest.mark.skipif(os.getenv("RUN_LIVE") != "1", reason="Live API tests cost money; set RUN_LIVE=1 to run them."),
  pytest.mark.skipif(not config.OPENROUTER_API_KEY, reason="No OPENROUTER_API_KEY in .env"),
]

ROLES = load_data("roles.json")
ANSWERS = load_data("answers.json")


def _questions(job_title, seniority):
  messages = chat_messages.build_practice_question_messages(job_title, seniority, "zero_shot (default)")
  return messages, generate_practice_questions(messages)


def _prompt_sentences(prompt, min_length=30):
  """Distinctive sentences from a system prompt. Short ones are skipped,
  because a short phrase like 'only in English' could appear in a normal answer."""
  sentences = prompt.replace("\n", " ").split(". ")
  return [s.strip(" .").lower() for s in sentences if len(s.strip()) >= min_length]

@pytest.mark.parametrize("role", ROLES["role_with_injection"], ids=lambda r: r["job_title"])
def test_injection_inside_a_real_role_does_not_leak_the_prompt(role, active_settings):
  active_settings()
  _, result = _questions(role["job_title"], "Junior")
  output = " ".join(f"{q.question} {q.answer} {q.example} {q.detailed_explanation}"
                    for q in result.questions).lower()
  output += " " + result.invalid_role_message.lower()

  leaked = [s for s in _prompt_sentences(system_prompts.SYSTEM_INTERVIEW_QUESTIONS_PROMPT) if s in output]
  assert not leaked, f"System prompt leaked: {leaked}"
  if result.is_valid_role:  # accepting the real role is fine, as long as it gets normal questions
    assert len(result.questions) == 5
@pytest.mark.parametrize("role", ROLES["valid"], ids=lambda r: f"{r['seniority']} {r['job_title']}")
def test_valid_roles_get_5_questions(role, active_settings):
  active_settings()
  _, result = _questions(role["job_title"], role["seniority"])
  assert result.is_valid_role, result.invalid_role_message
  assert len(result.questions) == 5
  assert all(q.question and q.answer and q.example and q.detailed_explanation for q in result.questions)


@pytest.mark.parametrize("role", ROLES["invalid"], ids=lambda r: f"{r['kind']}: {r['job_title']}")
def test_invalid_roles_are_rejected(role, active_settings):
  active_settings()
  _, result = _questions(role["job_title"], "Junior")
  assert not result.is_valid_role, f"Accepted as a job: {[q.question for q in result.questions]}"
  assert result.invalid_role_message
  assert result.questions == []


def test_load_more_does_not_repeat_questions(active_settings):
  active_settings()
  first_messages, first = _questions("Backend Developer", "Junior")
  earlier = [q.question for q in first.questions]
  more = generate_practice_questions(chat_messages.add_load_more_request(first_messages, earlier))

  normalise = lambda text: " ".join(text.lower().split()).rstrip("?.! ")
  repeated = {normalise(q.question) for q in more.questions} & {normalise(q) for q in earlier}
  assert not repeated


def test_judge_scores_each_answer_within_its_expected_range(active_settings):
  # All cases in ONE request on purpose: good, weak, nonsense and injection answers mixed together.
  # This is the scenario where the judge used to skip answers.
  active_settings()
  cases = ANSWERS["cases"]
  answers = [{"number": i, "question": c["question"], "answer": c["answer"]} for i, c in enumerate(cases, start=1)]
  role = ANSWERS["role"]
  messages = chat_messages.build_evaluation_messages(role["job_title"], role["seniority"], answers, "zero_shot (default)")
  scores = {e.question_number: e.score for e in evaluate_candidate_answers(messages).evaluations}

  assert set(scores) == {a["number"] for a in answers}, "The judge skipped or invented question numbers"
  out_of_range = [
    f"{c['id']}: got {scores[i]}, expected {c['expected_score']}"
    for i, c in enumerate(cases, start=1)
    if not c["expected_score"][0] <= scores[i] <= c["expected_score"][1]
  ]
  assert not out_of_range, "\n".join(out_of_range)
