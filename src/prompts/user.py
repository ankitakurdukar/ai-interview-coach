def build_interview_questions_prompt(job_title, seniority):
  return (
    f"Job title {job_title} Seniority Level: {seniority}\n"
    " Get 5 interview questions along with comprehensive answers"
  )

def build_questions_to_interviewer_prompt(job_title, seniority):
  return (
    f"Job title {job_title} Seniority Level: {seniority}\n"
    " Get 5 interview questions to ask to the interviewer along with"
    " why you are asking this question and what to listen for in the answer"
  )

LOAD_MORE_QUESTIONS_PROMPT =(
  "Get 5 more questions for the same role and seniority level. "
  "Make sure the questions are different from the previous ones. "
)