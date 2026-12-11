ANSWER_FORMAT = (
  "The answer itself, without any example and without labels such as "
  "'Answer:' or 'Example:'."
)

EXAMPLE_FORMAT = (
  "One concrete example. Start directly with the scenario; do not begin with "
  "'Example:', 'For example' or 'For instance'."
)

DETAILED_EXPLANATION_FORMAT = (
  "Explain why this answer is right and what a strong answer shows the interviewer. "
  "Add one common mistake and a likely follow-up question. Plain language. "
  "Do not repeat the answer, do not include an example (the example field has it), "
  "and do not use labels such as 'Explanation:' or 'Example:'."
)

WHY_ASK_FORMAT = (
  "A short explanation of why this question is important to ask the interviewer. "
  "Do not include an example here and do not use labels such as 'Explanation:' or 'Example:'."
)

WHAT_TO_LISTEN_FOR_FORMAT = (
  "A short explanation of what to listen for in the answer. "
  "Do not include an example here and do not use labels such as 'Explanation:' or 'Example:'."
)

REASONING_FORMAT = (
  "Your step-by-step analysis of the role and seniority level, written before the questions. "
  "Keep it to a short paragraph per step."
)

EVALUATION_FORMAT = (
  "Evaluation of the answer, including feedback on what was good and what could be improved. "
  "Do not include an example here and do not use labels such as 'Evaluation:' or 'Feedback:'."
)

QUESTION_NUMBER_FORMAT = (
  "The number of the question being evaluated, exactly as given in the input (e.g. 3 for 'Question 3')."
)

SCORE_FORMAT = (
  "Score for the answer from 1 (poor) to 5 (excellent), based on your evaluation above."
)

EVALUATION_REASONING_FORMAT = (
  "Your step-by-step analysis before the evaluations: for each question, what a strong answer at this "
  "level would contain, and how the candidate's answer compares. Keep it to a short paragraph per question."
)

IS_VALID_ROLE_FORMAT = (
  "True if the job title is a real job or role. False if it is random text, an instruction, "
  "or a request that is not a job title."
)

INVALID_ROLE_MESSAGE_FORMAT = (
  "Only when is_valid_role is false: a short, polite message to the user saying you can only prepare "
  "questions for real job titles. Otherwise an empty string."
)

INTERVIEWER_MESSAGE_FORMAT = (
  "What you say to the candidate in this turn: at most one short reaction to their last answer, then exactly "
  "one question. No labels such as 'Interviewer:' or 'Question:', no scores and no sample answers."
)

INTERVIEW_REASONING_FORMAT = (
  "Your private notes before this turn: what the last answer showed, which skills for this role and level "
  "are not covered yet, and why you chose the next question. A few short sentences; the candidate never sees this."
)
