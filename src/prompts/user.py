def format_role(job_title, seniority):
  """One shared format for the role, used by the real request and by the few-shot examples."""
  return f"Job title: {job_title}\nSeniority level: {seniority}"

def build_interview_questions_prompt(job_title, seniority):
  # No length words like "comprehensive" here: the verbosity setting controls answer length.
  return (
    f"{format_role(job_title, seniority)}\n"
    "Generate 5 interview questions for me to practise, with sample answers."
  )

def format_candidate_answers(candidate_answers):
  """Numbered question/answer pairs. Each answer sits inside <answer> tags, so the model can tell
  the candidate's text (data to evaluate) apart from our instructions."""
  return "\n\n".join(
    f"Question {item['number']}: {item['question']}\n"
    f"<answer number=\"{item['number']}\">\n"
    # Remove a closing tag typed by the user, so they can't "close" the answer and add instructions.
    f"{item['answer'].replace('</answer>', '')}\n"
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

LOAD_MORE_QUESTIONS_PROMPT =(
  "Get 5 more questions for the same role and seniority level. "
  "Make sure the questions are different from the previous ones. "
)
