def build_interview_questions_prompt(job_title, seniority):
  return (
    f"Job title {job_title} Seniority Level: {seniority}\n"
    " Get 5 interview questions along with comprehensive answers"
  )

LOAD_MORE_QUESTIONS_PROMPT =(
  "Get 5 more interview questions for the same role along with comprehensive answers. "
  "Do not repeat your questions. "
)