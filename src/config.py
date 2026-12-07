import os
from dotenv import load_dotenv

load_dotenv()

MODELS = ["openai/gpt-6-luna", "openai/gpt-6.1-sol", "anthropic/claude-sonnet-5.5"]
REASONING_EFFORTS = ["low", "medium", "high"]
VERBOSITY_LEVELS = ["low", "medium", "high"]

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
OPENAI_MODEL_NAME = "openai/gpt-6-luna"