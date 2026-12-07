import json


SYSTEM_INTERVIEW_QUESTIONS_PROMPT = (
  "You are a hiring manager with extensive experience in evaluating candidates on the basics and advanced knowledge on a topic. "
  "Write in plain prose.\n Never prefix text with labels such as 'Answer:' or 'Example:' .\n"
  "Never put an example inside the answer field; use the example field for it. \n"
  "Do not create questions that are too easy or too hard for the given seniority level. \n"
  "Do not create answers, descriptions or examples longer than a few sentences. \n"
)

sample_interview_question = {
  "jr_backend_dev": {
    "question": "What is the difference between SQL and NoSQL databases?",
    "answer": "SQL databases store data in tables with a fixed schema and relationships between them, while NoSQL databases store data"
    " in a more flexible, schema-less format.",
    "example": "A shop stores orders in PostgreSQL but product reviews in MongoDB because the reviews have a flexible structure.",
    "detailed_explanation": "Relational databases enforce structure up front and are great for complex queries, while"
    " NoSQL databases allow for rapid development and scaling with unstructured data."
  },
  "sr_sales_manager": {
      "question": "What strategies would you use to increase sales in a declining market?",
      "answer": "I would analyze market trends, identify new customer segments, and implement targeted marketing campaigns to attract those segments.",
      "example": "For a declining market in the tech industry, I would focus on emerging markets and create campaigns that highlight the unique value"
      " of our products to those customers.",
      "detailed_explanation": "In a declining market, it's crucial to adapt and find new opportunities. By analyzing trends and identifying "
      "untapped customer segments, we can create targeted strategies that address their specific needs and increase sales."
    }
}

SYSTEM_INTERVIEW_QUESTIONS_PROMPT_FEW_SHOT = SYSTEM_INTERVIEW_QUESTIONS_PROMPT + (
  "Here are a few examples of questions, answers, examples and detailed explanations. "
  "Use these examples to generate requested questions, answers, examples and detailed explanations. \n"

  "Example input: Job title: Backend Developer, Seniority: Junior \n"
  f"Example output:\n{json.dumps(sample_interview_question['jr_backend_dev'], indent=2)}\n"

  "Example input: Job title: Sales Manager, Seniority: Senior \n"
  f"Example output:\n{json.dumps(sample_interview_question['sr_sales_manager'], indent=2)}\n"
)

SYSTEM_INTERVIEW_QUESTIONS_PROMPT_CHAIN_OF_THOUGHT = SYSTEM_INTERVIEW_QUESTIONS_PROMPT + (
  "Before you generate the questions, answers, examples and detailed explanations, think step by step: \n"
  "1. What are the core topics and skills required for the given job title and seniority level?\n"
  "2. What are the most common questions asked in interviews for this role and seniority level?\n"
  "3. What are the best ways to answer these questions, including examples and detailed explanations?\n"
  "4. Generate the questions, answers, examples and detailed explanations based on your reasoning."
)

