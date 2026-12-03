from functools import lru_cache
from openai import OpenAI
import config

@lru_cache(maxsize=1)
def get_client():
  """Create OpenAI client once and reuse on each Streamlit run"""
  return OpenAI(base_url=config.OPENROUTER_BASE_URL, api_key=config.OPENROUTER_API_KEY)