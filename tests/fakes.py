"""A fake OpenRouter client for tests: no network, no cost, predictable answers.

It behaves like `OpenAI().chat.completions.parse(...)`: it returns an object with
`.choices[0].message.parsed` (an instance of the requested schema) and `.usage`.
Every call is recorded in `fake.calls`, so tests can check what the app sent.
"""
import re
from types import SimpleNamespace

from schemas import AnswerEvaluation, QuestionToCandidate, QuestionToInterviewer


def make_practice_question(n):
  return QuestionToCandidate(
    question=f"Practice question {n}?",
    answer=f"Sample answer {n}.",
    example=f"Example {n}.",
    detailed_explanation=f"Explanation {n}.",
  )


def make_interviewer_question(n):
  return QuestionToInterviewer(
    question=f"Interviewer question {n}?",
    why_ask=f"Why ask {n}.",
    what_to_listen_for=f"Listen for {n}.",
  )


def _numbers_to_evaluate(messages):
  """The evaluation prompt ends with '...for each of these question numbers: 1, 3.'"""
  match = re.search(r"question numbers: ([\d, ]+)", messages[-1]["content"])
  return [int(n) for n in match.group(1).split(",")] if match else []


class FakeClient:
  def __init__(self):
    self.calls = []            # the keyword arguments of every parse() call
    self.queued = []           # parsed results to return next, before the default ones
    self.error = None          # set to an exception to make the next call fail
    self.usage = SimpleNamespace(
      prompt_tokens=100, completion_tokens=200, cost=0.001,
      completion_tokens_details=SimpleNamespace(reasoning_tokens=50),
    )
    self._question_counter = 0
    # The real client is reached as client.chat.completions.parse(...)
    self.chat = SimpleNamespace(completions=SimpleNamespace(parse=self.parse))

  def parse(self, **kwargs):
    self.calls.append(kwargs)
    if self.error:
      error, self.error = self.error, None
      raise error
    parsed = self.queued.pop(0) if self.queued else self._default(kwargs["response_format"], kwargs["messages"])
    message = SimpleNamespace(parsed=parsed)
    return SimpleNamespace(choices=[SimpleNamespace(message=message)], usage=self.usage)

  def _default(self, schema, messages):
    """A valid answer for whichever schema was requested."""
    fields = schema.model_fields
    data = {}
    if "is_valid_role" in fields:
      data.update(is_valid_role=True, invalid_role_message="")
    if "reasoning" in fields:
      data["reasoning"] = "Step-by-step analysis."
    if "evaluations" in fields:
      data["evaluations"] = [AnswerEvaluation(question_number=n, evaluation=f"Feedback {n}.", score=3)
                             for n in _numbers_to_evaluate(messages)]
    if "message" in fields:  # mock interview: one interviewer turn
      self._question_counter += 1
      data["message"] = f"Interview question {self._question_counter}?"
    if "questions" in fields:
      item_schema = fields["questions"].annotation.__args__[0]
      make = make_interviewer_question if item_schema is QuestionToInterviewer else make_practice_question
      start = self._question_counter
      self._question_counter += 5
      data["questions"] = [make(n) for n in range(start + 1, start + 6)]
    return schema(**data)

  # Helpers for assertions
  @property
  def last_call(self):
    return self.calls[-1]

  @property
  def last_system_prompt(self):
    return self.last_call["messages"][0]["content"]

  @property
  def last_user_prompt(self):
    return self.last_call["messages"][-1]["content"]
