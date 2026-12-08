def format_role(job_title, seniority):
  """One shared format for the role, used by the real request and by the few-shot examples."""
  return f"Job title: {job_title}\nSeniority level: {seniority}"

def build_interview_questions_prompt(job_title, seniority):
  # No length words like "comprehensive" here: the verbosity setting controls answer length.
  return (
    f"{format_role(job_title, seniority)}\n"
    "Generate 5 interview questions for me to practise, with sample answers."
  )

def build_questions_to_interviewer_prompt(job_title, seniority):
  return (
    f"{format_role(job_title, seniority)}\n"
    "Generate 5 questions I can ask the interviewer, with why to ask each one "
    "and what to listen for in the answer."
  )

LOAD_MORE_QUESTIONS_PROMPT =(
  "Get 5 more questions for the same role and seniority level. "
  "Make sure the questions are different from the previous ones. "
)
