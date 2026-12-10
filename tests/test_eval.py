import csv
import json
from argparse import Namespace

import pytest

from evals.run_eval import CSV_COLUMNS, check_generation, run_evaluation
from evals.run_eval import parse_args
from tests.fakes import FakeClient, make_practice_question
from schemas import QuestionsToCandidateList
from evals.judge import CRITERIA, CriterionRating, QuestionSetJudgment, judge_question_set


def _result(questions=None, is_valid_role=True):
  return QuestionsToCandidateList(
    is_valid_role=is_valid_role,
    invalid_role_message="",
    questions=questions if questions is not None else [make_practice_question(i) for i in range(1, 6)],
  )


def test_automatic_check_rejects_four_questions():
  result = _result(questions=[make_practice_question(i) for i in range(1, 5)])
  checks = check_generation(result)
  assert not checks["check_exactly_5_questions"]


def test_automatic_check_rejects_empty_field():
  questions = [make_practice_question(i) for i in range(1, 6)]
  questions[0].answer = "  "
  checks = check_generation(_result(questions))
  assert not checks["check_no_empty_fields"]


def test_automatic_check_rejects_label_prefix():
  questions = [make_practice_question(i) for i in range(1, 6)]
  questions[0].example = "Example: a concrete situation."
  checks = check_generation(_result(questions))
  assert not checks["check_no_label_prefix"]


def test_automatic_check_rejects_punctuation_and_case_insensitive_duplicate():
  questions = [make_practice_question(i) for i in range(1, 6)]
  questions[1].question = questions[0].question.rstrip("?").upper() + "!"
  checks = check_generation(_result(questions))
  assert not checks["check_no_duplicate_questions"]


@pytest.mark.parametrize("valid", [False])
def test_automatic_check_rejects_invalid_role(valid):
  assert not check_generation(_result(is_valid_role=valid))["check_valid_role"]


def test_dry_run_writes_results_and_summary(tmp_path, capsys):
  args = Namespace(
    runs=1,
    limit_roles=1,
    model="openai/gpt-6-luna",
    judge_model="anthropic/claude-sonnet-5.5",
    reasoning="medium",
    verbosity="medium",
    estimated_cost_per_call=0.01,
    dry_run=True,
    yes=False,
  )
  result_dir = run_evaluation(args, tmp_path)
  output = capsys.readouterr().out
  assert "Question-set judge calibration: 8/8 criterion ranges matched." in output
  assert "WARNING: one or more question-set judge calibration ranges were missed." not in output

  with (result_dir / "results.csv").open(newline="", encoding="utf-8") as file:
    rows = list(csv.DictReader(file))
  assert len(rows) == 3
  assert set(CSV_COLUMNS).issubset(rows[0])
  assert {"relevance_score", "relevance_justification", "generator_cost_usd",
          "judge_cost_usd", "check_exactly_5_questions"}.issubset(rows[0])
  assert (result_dir / "summary.md").is_file()
  summary = (result_dir / "summary.md").read_text(encoding="utf-8")
  assert "Results by technique" in summary
  assert "App answer-evaluator check" in summary
  assert "Question-set judge calibration" in summary
  assert "Question-set judge calibration: **8/8** criterion ranges matched." in summary
  assert "| generic | seniority_fit | not checked | 3 | not checked |" in summary
  assert "| seniority_mismatch | relevance | not checked | 3 | not checked |" in summary
  assert "| repetitive | answer_quality | not checked | 3 | not checked |" in summary
  assert all(f"| {case} |" in summary for case in (
    "good", "generic", "seniority_mismatch", "repetitive"
  ))
  assert "Role limit: 1" in summary
  assert len(list((result_dir / "raw").glob("*.json"))) == 3
  raw = json.loads(next((result_dir / "raw").glob("*.json")).read_text(encoding="utf-8"))
  assert len(raw["generation"]["questions"]) == 5


def test_judge_calibration_data_has_five_schema_valid_items_and_ranges():
  from evals.run_eval import JUDGE_CALIBRATION_DATA, _load_json
  from schemas import QuestionToCandidate

  cases = _load_json(JUDGE_CALIBRATION_DATA)
  assert {case["id"] for case in cases} == {
    "good", "generic", "seniority_mismatch", "repetitive"
  }
  for case in cases:
    assert len(case["questions"]) == 5
    assert all(set(item) == set(QuestionToCandidate.model_fields) for item in case["questions"])
    assert all(QuestionToCandidate(**item) for item in case["questions"])
    assert set(case["expected_scores"]).issubset(CRITERIA)
    assert all(
      len(bounds) == 2 and 1 <= bounds[0] <= bounds[1] <= 5
      for bounds in case["expected_scores"].values()
    )
  by_id = {case["id"]: case for case in cases}
  assert by_id["good"]["expected_scores"] == {criterion: [4, 5] for criterion in CRITERIA}
  assert by_id["generic"]["expected_scores"]["relevance"] == [1, 2]
  assert set(by_id["generic"]["expected_scores"]) == {"relevance"}
  assert by_id["seniority_mismatch"]["expected_scores"]["seniority_fit"] == [1, 2]
  assert set(by_id["seniority_mismatch"]["expected_scores"]) == {"seniority_fit"}
  assert by_id["repetitive"]["expected_scores"]["diversity"] == [1, 2]
  assert set(by_id["repetitive"]["expected_scores"]) == {"diversity"}


def test_limit_roles_cli_option_defaults_to_all_and_accepts_positive_limit():
  assert parse_args([]).limit_roles is None
  assert parse_args(["--limit-roles", "2"]).limit_roles == 2
  with pytest.raises(SystemExit):
    parse_args(["--limit-roles", "0"])


def test_judge_escapes_markup_without_html_escaping_json_quotes(monkeypatch):
  import evals.judge as judge_module

  fake = FakeClient()
  fake.queued.append(QuestionSetJudgment(**{
    criterion: CriterionRating(justification="fixture", score=3)
    for criterion in CRITERIA
  }))
  monkeypatch.setattr(judge_module.llm_client, "get_client", lambda: fake)

  question = {
    "question": 'What is a <service> & "worker"?',
    "answer": "A test answer.",
    "example": "A test example.",
    "detailed_explanation": "A test explanation.",
  }
  judge_question_set("Backend Developer", "Junior", [question], "judge-model")
  prompt = fake.last_user_prompt
  encoded = prompt.split("<generated_questions>", 1)[1].split("</generated_questions>", 1)[0]
  parsed = json.loads(encoded)
  assert parsed[0]["question"] == 'What is a &lt;service&gt; &amp; "worker"?'
  assert "&quot;" not in encoded
