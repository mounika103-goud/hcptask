import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Groq API Key setup - must be provided via environment variable
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# Groq LLM model setup with fallback to llama-3.1-8b-instant (llama-3.3-70b-versatile rate limit exceeded)
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./crm_interactions.db")

