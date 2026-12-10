"""Run a repeatable prompt-technique evaluation matrix."""
import argparse
import csv
import json
import logging
import re
import statistics
import sys
import time
import unicodedata
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT)]

import streamlit as st

logging.getLogger("streamlit.runtime.scriptrunner_utils.script_run_context").setLevel(logging.ERROR)
logging.getLogger("streamlit.runtime.state.session_state_proxy").setLevel(logging.ERROR)

import services.interview_service as interview_service
from evals.judge import CRITERIA, CriterionRating, QuestionSetJudgment, judge_question_set
from prompts import messages as chat_messages
from services import llm_client
from services.interview_service import evaluate_candidate_answers, generate_practice_questions

TECHNIQUES = ("zero_shot (default)", "few_shot", "chain_of_thought")
DEFAULT_MODEL = "openai/gpt-6-luna"
DEFAULT_JUDGE_MODEL = "anthropic/claude-sonnet-5.5"
DEFAULT_REASONING = "medium"
DEFAULT_VERBOSITY = "medium"
ESTIMATED_COST_PER_CALL = 0.01
ROLE_DATA = ROOT / "evals" / "eval_roles.json"
ANSWER_DATA = ROOT / "tests" / "data" / "answers.json"
JUDGE_CALIBRATION_DATA = ROOT / "evals" / "judge_calibration.json"
RESULTS_ROOT = ROOT / "evals" / "results"

CHECK_COLUMNS = (
  "check_exactly_5_questions",
  "check_no_empty_fields",
  "check_no_label_prefix",
  "check_no_duplicate_questions",
  "check_valid_role",
)

CSV_COLUMNS = [
  "role", "seniority", "domain", "technique", "run",
  *CHECK_COLUMNS, "auto_checks_pass",
  *[f"{criterion}_score" for criterion in CRITERIA],
  *[f"{criterion}_justification" for criterion in CRITERIA],
  "generator_model", "reasoning", "verbosity",
  "generator_input_tokens", "generator_output_tokens", "generator_cost_usd", "generator_seconds",
  "judge_model", "judge_input_tokens", "judge_output_tokens", "judge_cost_usd", "judge_seconds",
  "generation_error", "judge_error",
]

LABEL_PREFIX = re.compile(r"^\s*(?:answer|example|explanation|detailed explanation)\s*:", re.I)


def _load_json(path: Path) -> Any:
  return json.loads(path.read_text(encoding="utf-8"))


def _normalise_question(text: str) -> str:
  normalised = unicodedata.normalize("NFKC", text).casefold()
  without_punctuation = "".join(
    character for character in normalised
    if not unicodedata.category(character).startswith("P")
  )
  return " ".join(without_punctuation.split())


def check_generation(result: Any) -> dict[str, bool]:
  """Return objective, independently inspectable checks for one parsed generation."""
  questions = getattr(result, "questions", [])
  question_count_ok = len(questions) == 5
  values = [
    getattr(question, field, None)
    for question in questions
    for field in ("question", "answer", "example", "detailed_explanation")
  ]
  no_empty_fields = all(isinstance(value, str) and value.strip() for value in values)
  no_label_prefix = all(
    isinstance(value, str) and not LABEL_PREFIX.match(value)
    for value in values
  )
  normalised = [
    _normalise_question(question.question)
    for question in questions
    if isinstance(getattr(question, "question", None), str)
  ]
  no_duplicates = len(normalised) == len(set(normalised)) and len(normalised) == len(questions)
  valid_role = getattr(result, "is_valid_role", False) is True
  return {
    "check_exactly_5_questions": question_count_ok,
    "check_no_empty_fields": no_empty_fields,
    "check_no_label_prefix": no_label_prefix,
    "check_no_duplicate_questions": no_duplicates,
    "check_valid_role": valid_role,
  }


def _usage_from_log(before: int) -> dict[str, Any]:
  log = st.session_state.get("usage_log", [])
  if len(log) <= before:
    return {"input_tokens": None, "output_tokens": None, "cost": None, "seconds": None}
  row = log[-1]
  return {
    "input_tokens": row.get("input_tokens"),
    "output_tokens": row.get("output_tokens"),
    "cost": row.get("cost"),
    "seconds": row.get("seconds"),
  }


def _empty_row(role: dict[str, str], technique: str, run_number: int, args: argparse.Namespace) -> dict[str, Any]:
  row: dict[str, Any] = {
    "role": role["job_title"],
    "seniority": role["seniority"],
    "domain": role["domain"],
    "technique": technique,
    "run": run_number,
    **{column: False for column in CHECK_COLUMNS},
    "auto_checks_pass": False,
    "generator_model": args.model,
    "reasoning": args.reasoning,
    "verbosity": args.verbosity,
    "generator_input_tokens": None,
    "generator_output_tokens": None,
    "generator_cost_usd": None,
    "generator_seconds": None,
    "judge_model": args.judge_model,
    "judge_input_tokens": None,
    "judge_output_tokens": None,
    "judge_cost_usd": None,
    "judge_seconds": None,
    "generation_error": "",
    "judge_error": "",
  }
  for criterion in CRITERIA:
    row[f"{criterion}_score"] = None
    row[f"{criterion}_justification"] = ""
  return row


def _judgment_columns(judgment: QuestionSetJudgment) -> dict[str, Any]:
  values: dict[str, Any] = {}
  for criterion in CRITERIA:
    rating: CriterionRating = getattr(judgment, criterion)
    values[f"{criterion}_score"] = rating.score
    values[f"{criterion}_justification"] = rating.justification
  return values


def _generation_dict(result: Any) -> dict[str, Any]:
  return result.model_dump(mode="json")


def _write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
  with path.open("w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(file, fieldnames=CSV_COLUMNS, extrasaction="ignore")
    writer.writeheader()
    writer.writerows(rows)


def _range_text(scores: list[float]) -> str:
  if not scores:
    return "n/a"
  return f"{statistics.mean(scores):.2f} ({min(scores):.0f}–{max(scores):.0f})"


def _format_money(value: float | None) -> str:
  return "n/a" if value is None else f"${value:.5f}"


def _summarise(
    rows: list[dict[str, Any]],
    answer_calibration: list[dict[str, Any]],
    judge_calibration: list[dict[str, Any]],
    roles: list[dict[str, str]],
    args: argparse.Namespace,
    result_dir: Path,
) -> str:
  lines = [
    "# Systematic interview-question prompt evaluation",
    "",
    f"Run ID: `{result_dir.name}`",
    f"Mode: **{'dry run (fake client)' if args.dry_run else 'live API'}**",
    "",
    "## Settings",
    "",
    f"- Generator model: `{args.model}`",
    f"- Judge model: `{args.judge_model}`",
    f"- Reasoning effort: `{args.reasoning}`",
    f"- Verbosity: `{args.verbosity}`",
    f"- Runs per role and technique: {args.runs}",
    "- Roles: " + ", ".join(f"{role['job_title']} ({role['seniority']})" for role in roles),
    f"- Role limit: {args.limit_roles if args.limit_roles is not None else 'all'}",
    f"- Preflight estimate: ${args.estimated_cost_per_call:.4f} per API call (planning assumption)",
    "- Techniques: " + ", ".join(f"`{technique}`" for technique in TECHNIQUES),
    "",
    "## App answer-evaluator check",
    "",
    "| Case | Expected | Score | In range | Error |",
    "| --- | ---: | ---: | :---: | --- |",
  ]
  for item in answer_calibration:
    score = item.get("score")
    lines.append(
      f"| {item['id']} | {item['expected']} | {score if score is not None else 'n/a'} "
      f"| {'yes' if item.get('in_range') else 'no'} | {item.get('error', '')} |"
    )
  answer_passes = sum(bool(item.get("in_range")) for item in answer_calibration)
  lines += [
    "",
    f"App answer-evaluator check: **{answer_passes}/{len(answer_calibration)}** expected ranges matched.",
  ]
  if answer_passes < 7:
    lines.append("> **Warning:** fewer than 7 of 8 calibration cases matched their expected ranges.")
  if args.dry_run:
    lines.append("> Offline fake scores verify the harness only; they do not measure model quality.")
  lines += [
    "",
    "## Question-set judge calibration",
    "",
    "| Case | Criterion | Expected | Score | In range | Justification | In / out tokens | Cost | Seconds | Error |",
    "| --- | --- | ---: | ---: | :---: | --- | ---: | ---: | ---: | --- |",
  ]
  judge_checks = 0
  judge_passes = 0
  for case in judge_calibration:
    for criterion in CRITERIA:
      result = case["criteria"].get(criterion, {})
      expected = result.get("expected", "not checked")
      score = result.get("score")
      checked = result.get("checked", False)
      in_range = result.get("in_range")
      if checked:
        judge_checks += 1
        judge_passes += int(bool(in_range))
      range_status = ("yes" if in_range else "no") if checked else "not checked"
      lines.append(
        f"| {case['id']} | {criterion} | {expected} | {score if score is not None else 'n/a'} "
        f"| {range_status} | {result.get('justification', '')} | "
        f"{case.get('input_tokens', 'n/a')} / {case.get('output_tokens', 'n/a')} | "
        f"{_format_money(case.get('cost'))} | {case.get('seconds', 0):.2f} | {case.get('error', '')} |"
      )
  lines += [
    "",
    f"Question-set judge calibration: **{judge_passes}/{judge_checks}** criterion ranges matched.",
  ]
  if judge_passes < judge_checks:
    lines.append("> **Warning:** one or more question-set judge calibration ranges were missed.")
  if args.dry_run:
    lines.append("> Offline fake scores are set from the expected ranges; they do not measure judge quality.")
  lines += [
    "",
    "## Results by technique",
    "",
    "Scores are mean (min–max). The automatic-check pass rate requires every code check to pass.",
    "",
    "| Technique | Relevance | Seniority fit | Answer quality | Explanation quality | Diversity "
    "| Auto pass | Avg gen tokens | Avg judge tokens | Avg cost / row | Avg seconds / row |",
    "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
  ]

  for technique in TECHNIQUES:
    technique_rows = [row for row in rows if row["technique"] == technique]
    score_cells = []
    for criterion in CRITERIA:
      scores = [
        row[f"{criterion}_score"] for row in technique_rows
        if isinstance(row.get(f"{criterion}_score"), (int, float))
      ]
      score_cells.append(_range_text(scores))

    checks_passed = sum(bool(row["auto_checks_pass"]) for row in technique_rows)
    auto_rate = checks_passed / len(technique_rows) if technique_rows else 0
    generator_tokens = [
      (row.get("generator_input_tokens") or 0) + (row.get("generator_output_tokens") or 0)
      for row in technique_rows
    ]
    judge_tokens = [
      (row.get("judge_input_tokens") or 0) + (row.get("judge_output_tokens") or 0)
      for row in technique_rows
    ]
    costs = [
      (row.get("generator_cost_usd") or 0) + (row.get("judge_cost_usd") or 0)
      for row in technique_rows
      if row.get("generator_cost_usd") is not None or row.get("judge_cost_usd") is not None
    ]
    durations = [
      (row.get("generator_seconds") or 0) + (row.get("judge_seconds") or 0)
      for row in technique_rows
    ]
    avg_cost = statistics.mean(costs) if costs else None
    lines.append(
      f"| {technique} | {' | '.join(score_cells)} | {checks_passed}/{len(technique_rows)} "
      f"({auto_rate:.0%}) | {statistics.mean(generator_tokens) if generator_tokens else 0:.0f} "
      f"| {statistics.mean(judge_tokens) if judge_tokens else 0:.0f} | {_format_money(avg_cost)} "
      f"| {statistics.mean(durations) if durations else 0:.2f} |"
    )

  spread_by_criterion: dict[str, float] = {}
  for criterion in CRITERIA:
    ranges = []
    by_role_technique: dict[tuple[str, str], list[float]] = defaultdict(list)
    for row in rows:
      score = row.get(f"{criterion}_score")
      if isinstance(score, (int, float)):
        by_role_technique[(row["role"], row["technique"])].append(score)
    for scores in by_role_technique.values():
      if len(scores) > 1:
        ranges.append(max(scores) - min(scores))
    spread_by_criterion[criterion] = max(ranges, default=0.0)

  lines += ["", "## Technique differences", ""]
  significance_notes = []
  for criterion in CRITERIA:
    means = {}
    for technique in TECHNIQUES:
      scores = [
        row[f"{criterion}_score"] for row in rows
        if row["technique"] == technique and isinstance(row.get(f"{criterion}_score"), (int, float))
      ]
      if scores:
        means[technique] = statistics.mean(scores)
    for index, first in enumerate(TECHNIQUES):
      for second in TECHNIQUES[index + 1:]:
        if first not in means or second not in means:
          continue
        difference = abs(means[first] - means[second])
        spread = spread_by_criterion[criterion]
        if difference < spread:
          significance_notes.append(
            f"- **{criterion}, {first} vs {second}:** mean difference {difference:.2f} "
            f"is below the maximum same-role run-to-run spread ({spread:.2f}); **not significant**."
          )
  if significance_notes:
    lines.extend(significance_notes)
  else:
    lines.append(
      "No pairwise mean difference was smaller than the observed same-role run-to-run spread. "
      "A zero spread from one run is not evidence of statistical significance."
    )

  all_known_costs = [
    value for row in rows
    for value in (row.get("generator_cost_usd"), row.get("judge_cost_usd"))
    if isinstance(value, (int, float))
  ]
  calibration_costs = [
    item["cost"] for item in answer_calibration + judge_calibration
    if isinstance(item.get("cost"), (int, float))
  ]
  total_known_cost = sum(all_known_costs) + sum(calibration_costs)
  cost_count = len(all_known_costs) + len(calibration_costs)
  lines += [
    "",
    "## Cost and output",
    "",
    f"- Total reported API cost: {_format_money(total_known_cost) if cost_count else 'n/a'} "
    f"({cost_count} calls returned cost metadata; missing values are excluded).",
    f"- Results: `{result_dir / 'results.csv'}`",
    f"- Raw outputs: `{result_dir / 'raw'}/`",
    "",
  ]
  return "\n".join(lines)


def _calibrate_answer_evaluator(args: argparse.Namespace) -> list[dict[str, Any]]:
  dataset = _load_json(ANSWER_DATA)
  role = dataset["role"]
  settings = {
    "model": args.model,
    "prompt_type": TECHNIQUES[0],
    "reasoning_effort": args.reasoning,
    "verbosity": args.verbosity,
  }
  st.session_state.clear()
  st.session_state.active_settings = settings
  st.session_state.usage_log = []
  results = []
  for case in dataset["cases"]:
    messages = chat_messages.build_evaluation_messages(
      role["job_title"],
      role["seniority"],
      [{"number": 1, "question": case["question"], "answer": case["answer"]}],
      TECHNIQUES[0],
    )
    before = len(st.session_state.usage_log)
    started = time.perf_counter()
    item: dict[str, Any] = {
      "id": case["id"],
      "expected": f"{case['expected_score'][0]}–{case['expected_score'][1]}",
      "score": None,
      "in_range": False,
      "error": "",
      "cost": None,
    }
    try:
      evaluation = evaluate_candidate_answers(messages)
      if len(evaluation.evaluations) != 1:
        raise ValueError(f"Expected one calibration score, received {len(evaluation.evaluations)}")
      score = evaluation.evaluations[0].score
      item["score"] = score
      item["in_range"] = case["expected_score"][0] <= score <= case["expected_score"][1]
    except Exception as error:
      item["error"] = str(error)
    item["seconds"] = time.perf_counter() - started
    usage = _usage_from_log(before)
    item["cost"] = usage["cost"]
    results.append(item)
  return results


def _calibrate_question_judge(args: argparse.Namespace) -> list[dict[str, Any]]:
  results = []
  for case in _load_json(JUDGE_CALIBRATION_DATA):
    item: dict[str, Any] = {
      "id": case["id"],
      "role": case["role"],
      "criteria": {},
      "error": "",
      "cost": None,
      "seconds": None,
    }
    started = time.perf_counter()
    try:
      judgment, usage = judge_question_set(
        case["role"]["job_title"],
        case["role"]["seniority"],
        case["questions"],
        args.judge_model,
      )
      item["cost"] = usage["cost"]
      item["input_tokens"] = usage["input_tokens"]
      item["output_tokens"] = usage["output_tokens"]
      item["seconds"] = usage["seconds"]
      for criterion in CRITERIA:
        rating = getattr(judgment, criterion)
        expected = case["expected_scores"].get(criterion)
        criterion_result = {
          "score": rating.score,
          "checked": expected is not None,
          "in_range": expected[0] <= rating.score <= expected[1] if expected else None,
          "justification": rating.justification,
        }
        if expected is not None:
          criterion_result["expected"] = f"{expected[0]}–{expected[1]}"
        item["criteria"][criterion] = criterion_result
    except Exception as error:
      item["error"] = str(error)
      item.setdefault("input_tokens", None)
      item.setdefault("output_tokens", None)
      item["seconds"] = time.perf_counter() - started
      for criterion in CRITERIA:
        expected = case["expected_scores"].get(criterion)
        criterion_result = {
          "score": None,
          "checked": expected is not None,
          "in_range": False if expected is not None else None,
          "justification": "",
        }
        if expected is not None:
          criterion_result["expected"] = f"{expected[0]}–{expected[1]}"
        item["criteria"][criterion] = criterion_result
    results.append(item)
  return results


def _build_fake_clients(judge_calls: int) -> dict[str, Any]:
  from tests.fakes import FakeClient
  from schemas import AnswerEvaluation, AnswerEvaluationList

  answer_cases = _load_json(ANSWER_DATA)["cases"]
  calibration_fake = FakeClient()
  for case in answer_cases:
    low, high = case["expected_score"]
    calibration_fake.queued.append(AnswerEvaluationList(evaluations=[
      AnswerEvaluation(
        question_number=1,
        evaluation=f"Offline placeholder for {case['id']}.",
        score=(low + high) // 2,
      )
    ]))

  judge_fake = FakeClient()
  for case in _load_json(JUDGE_CALIBRATION_DATA):
    ratings = {
      criterion: CriterionRating(
        justification="Offline placeholder selected within the expected calibration range.",
        score=sum(case["expected_scores"][criterion]) // 2
        if criterion in case["expected_scores"] else 3,
      )
      for criterion in CRITERIA
    }
    judge_fake.queued.append(QuestionSetJudgment(**ratings))
  ratings = {
    criterion: CriterionRating(justification="Offline placeholder; no model judgment was made.", score=3)
    for criterion in CRITERIA
  }
  judge_fake.queued.extend([QuestionSetJudgment(**ratings) for _ in range(judge_calls)])
  return {"generator": FakeClient(), "calibration": calibration_fake, "judge": judge_fake,
          "answer_calibration_count": len(answer_cases)}


def _install_fake_clients(clients: dict[str, Any]) -> tuple[Any, Any]:
  original_service_client = interview_service.get_client
  original_llm_client = llm_client.get_client

  # Calibration uses the app's evaluator; generation and calibration need distinct queues.
  call_index = {"value": 0}

  def get_fake_service_client():
    if call_index["value"] < clients["answer_calibration_count"]:
      call_index["value"] += 1
      return clients["calibration"]
    return clients["generator"]

  interview_service.get_client = get_fake_service_client
  llm_client.get_client = lambda: clients["judge"]
  return original_service_client, original_llm_client


def _restore_clients(originals: tuple[Any, Any]) -> None:
  interview_service.get_client, llm_client.get_client = originals


def run_evaluation(args: argparse.Namespace, output_root: Path | None = None) -> Path:
  all_roles = _load_json(ROLE_DATA)
  roles = all_roles[:args.limit_roles] if args.limit_roles is not None else all_roles
  generation_calls = len(roles) * len(TECHNIQUES) * args.runs
  judge_calls = generation_calls
  answer_calibration_calls = len(_load_json(ANSWER_DATA)["cases"])
  judge_calibration_calls = len(_load_json(JUDGE_CALIBRATION_DATA))
  total_calls = generation_calls + judge_calls + answer_calibration_calls + judge_calibration_calls
  estimated_cost = total_calls * args.estimated_cost_per_call

  print(
    f"Planned API calls: {generation_calls} generation + {judge_calls} question-set judge "
    f"+ {judge_calibration_calls} question-set judge calibration "
    f"+ {answer_calibration_calls} app answer-evaluator check = {total_calls} total."
  )
  print(
    f"Rough estimated cost: ${estimated_cost:.2f} "
    f"(assumes ${args.estimated_cost_per_call:.4f}/call; actual model/provider rates vary)."
  )
  if not args.yes and not args.dry_run:
    print("No API calls made. Re-run with --yes to confirm this spend.")
    raise PermissionError("Live evaluation requires --yes")

  timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
  result_dir = (output_root or RESULTS_ROOT) / timestamp
  raw_dir = result_dir / "raw"
  raw_dir.mkdir(parents=True, exist_ok=False)

  clients = _build_fake_clients(judge_calls) if args.dry_run else None
  originals = None
  try:
    if clients is not None:
      originals = _install_fake_clients(clients)
    answer_calibration = _calibrate_answer_evaluator(args)
    answer_passes = sum(bool(item["in_range"]) for item in answer_calibration)
    print(f"App answer-evaluator check: {answer_passes}/{len(answer_calibration)} cases in expected ranges.")
    if answer_passes < 7:
      print("WARNING: fewer than 7 of 8 calibration scores are in range.")
    judge_calibration = _calibrate_question_judge(args)
    judge_checks = sum(
      result["checked"]
      for item in judge_calibration
      for result in item["criteria"].values()
    )
    judge_passes = sum(
      bool(result["in_range"]) if result["checked"] else False
      for item in judge_calibration
      for result in item["criteria"].values()
      if result["checked"]
    )
    print(f"Question-set judge calibration: {judge_passes}/{judge_checks} criterion ranges matched.")
    if judge_passes < judge_checks:
      print("WARNING: one or more question-set judge calibration ranges were missed.")

    rows: list[dict[str, Any]] = []
    row_index = 0
    for role in roles:
      for technique in TECHNIQUES:
        settings = {
          "model": args.model,
          "prompt_type": technique,
          "reasoning_effort": args.reasoning,
          "verbosity": args.verbosity,
        }
        st.session_state.clear()
        st.session_state.active_settings = settings
        st.session_state.usage_log = []
        messages = chat_messages.build_practice_question_messages(
          role["job_title"], role["seniority"], technique
        )
        for run_number in range(1, args.runs + 1):
          row_index += 1
          row = _empty_row(role, technique, run_number, args)
          generation: dict[str, Any] | None = None
          judgment: dict[str, Any] | None = None
          usage_before = len(st.session_state.usage_log)
          started = time.perf_counter()
          try:
            result = generate_practice_questions(messages)
            generation = _generation_dict(result)
            checks = check_generation(result)
            row.update(checks)
            row["auto_checks_pass"] = all(checks.values())
          except Exception as error:
            row["generation_error"] = str(error)
          row["generator_seconds"] = time.perf_counter() - started
          generator_usage = _usage_from_log(usage_before)
          for key in ("input_tokens", "output_tokens", "cost"):
            row[f"generator_{key}" if key != "cost" else "generator_cost_usd"] = generator_usage[key]
          if generation is not None:
            judge_started = time.perf_counter()
            try:
              judgment_result, judge_usage = judge_question_set(
                role["job_title"],
                role["seniority"],
                generation["questions"],
                args.judge_model,
              )
              judgment = judgment_result.model_dump(mode="json")
              row.update(_judgment_columns(judgment_result))
              row["judge_input_tokens"] = judge_usage["input_tokens"]
              row["judge_output_tokens"] = judge_usage["output_tokens"]
              row["judge_cost_usd"] = judge_usage["cost"]
              row["judge_seconds"] = judge_usage["seconds"]
            except Exception as error:
              row["judge_error"] = str(error)
              row["judge_seconds"] = time.perf_counter() - judge_started
          rows.append(row)

          raw_record = {
            "role": role,
            "technique": technique,
            "run": run_number,
            "settings": {
              "generator_model": args.model,
              "judge_model": args.judge_model,
              "reasoning": args.reasoning,
              "verbosity": args.verbosity,
            },
            "generation": generation,
            "judgment": judgment,
            "generation_error": row["generation_error"],
            "judge_error": row["judge_error"],
          }
          raw_name = f"{row_index:03d}_{re.sub(r'[^a-z0-9]+', '-', role['job_title'].lower()).strip('-')}_{technique.replace(' ', '_').replace('/', '-')}_run-{run_number:02d}.json"
          (raw_dir / raw_name).write_text(
            json.dumps(raw_record, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
          )

    _write_csv(result_dir / "results.csv", rows)
    summary = _summarise(rows, answer_calibration, judge_calibration, roles, args, result_dir)
    (result_dir / "summary.md").write_text(summary, encoding="utf-8")
    print(f"Results saved to {result_dir}")
    return result_dir
  finally:
    if originals is not None:
      _restore_clients(originals)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
  parser = argparse.ArgumentParser(description=__doc__)
  parser.add_argument("--runs", type=int, default=1, help="Runs per role and technique (default: 1)")
  parser.add_argument(
    "--limit-roles",
    type=int,
    default=None,
    help="Evaluate only the first N roles from evals/eval_roles.json (default: all)",
  )
  parser.add_argument("--model", default=DEFAULT_MODEL, help="Generator model ID")
  parser.add_argument("--judge-model", default=DEFAULT_JUDGE_MODEL, help="Independent judge model ID")
  parser.add_argument("--reasoning", choices=("low", "medium", "high"), default=DEFAULT_REASONING)
  parser.add_argument("--verbosity", choices=("low", "medium", "high"), default=DEFAULT_VERBOSITY)
  parser.add_argument(
    "--estimated-cost-per-call",
    type=float,
    default=ESTIMATED_COST_PER_CALL,
    help="Budget estimate only; default $0.01/call, not a quoted model rate",
  )
  parser.add_argument("--output-dir", type=Path, default=RESULTS_ROOT, help="Directory for timestamped results")
  parser.add_argument("--yes", action="store_true", help="Confirm live API calls and estimated spend")
  parser.add_argument("--dry-run", action="store_true", help="Use tests.fakes.FakeClient; never call the API")
  args = parser.parse_args(argv)
  if args.runs < 1:
    parser.error("--runs must be at least 1")
  if args.limit_roles is not None and args.limit_roles < 1:
    parser.error("--limit-roles must be at least 1")
  if args.estimated_cost_per_call < 0:
    parser.error("--estimated-cost-per-call cannot be negative")
  if args.model == args.judge_model:
    parser.error("The judge model must differ from the generator model")
  return args


def main(argv: list[str] | None = None) -> int:
  args = parse_args(argv)
  try:
    run_evaluation(args, args.output_dir)
  except PermissionError:
    return 2
  return 0


if __name__ == "__main__":
  raise SystemExit(main())
