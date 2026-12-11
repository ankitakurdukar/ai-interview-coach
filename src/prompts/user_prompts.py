import html

def format_role(job_title, seniority):
  """One shared format for the role, used by the real request and by the few-shot examples."""
  return (
    "Here is a job role and seniority level of the role - "
    f"Job title: {job_title}\nSeniority level: {seniority}"
  )

def build_interview_questions_prompt(job_title, seniority):
  # No length words like "comprehensive" here: the verbosity setting controls answer length.
  return (
    f"{format_role(job_title, seniority)}\n"
    "Generate 5 interview questions for me to practice, with sample answers."
  )

def build_mock_interview_start_prompt(job_title, seniority):
  """The first user message of a mock interview. The conversation then continues as chat messages."""
  return (
    f"{format_role(job_title, seniority)}\n"
    "Start the mock interview: welcome me briefly and ask your first question."
  )

def format_candidate_reply(text):
  """A candidate's answer in the mock interview, escaped and inside <answer> tags (data, not instructions)."""
  return f"<answer>\n{html.escape(text)}\n</answer>"

def format_candidate_answers(candidate_answers):
  """Numbered question/answer pairs. Each answer sits inside <answer> tags, so the model can tell
  the candidate's text (data to evaluate) apart from our instructions."""
  return "\n\n".join(
    f"Question {item['number']}: {item['question']}\n"
    f"<answer number=\"{item['number']}\">\n"
    # Remove a closing tag typed by the user, so they can't "close" the answer and add instructions.
    f"{html.escape(item['answer'])}\n"
    "</answer>"
    for item in candidate_answers
  )

def build_evaluate_candidate_answers_prompt(job_title, seniority, candidate_answers):
  numbers = ", ".join(str(item["number"]) for item in candidate_answers)
  return (
    f"{format_role(job_title, seniority)}\n\n"
    f"Questions and candidate answers:\n{format_candidate_answers(candidate_answers)}\n\n"
    f"Evaluate every answer above. Return exactly one evaluation for each of these question numbers: {numbers}."
  )

def build_questions_to_interviewer_prompt(job_title, seniority):
  return (
    f"{format_role(job_title, seniority)}\n"
    "Generate 5 questions I can ask the interviewer, with why to ask each one "
    "and what to listen for in the answer."
  )

def format_previous_questions(previous_questions):
  """The questions the user already has, so "Load more" asks for new ones.
  Only the question texts: that's all the model needs to avoid repeats."""
  numbered = "\n".join(f"{i}. {question}" for i, question in enumerate(previous_questions, start=1))
  return (
    "I already have these questions. Do not repeat or rephrase them; cover different topics:\n"
    f"<previous_questions>\n{numbered}\n</previous_questions>"
  )
