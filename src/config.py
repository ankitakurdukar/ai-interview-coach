import os
from dotenv import load_dotenv

load_dotenv()

MODELS = ["openai/gpt-6-luna", "openai/gpt-6.1-sol", "anthropic/claude-sonnet-5.5"]
REASONING_EFFORTS = ["low", "medium", "high"]
VERBOSITY_LEVELS = ["low", "medium", "high"]

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"

MAX_QUESTIONS = 25
MAX_INTERVIEW_QUESTIONS = 6  # questions per mock interview