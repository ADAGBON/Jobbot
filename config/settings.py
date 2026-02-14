import os
from dotenv import load_dotenv

load_dotenv()

# LLM Settings
LLM_PROVIDER = "ollama"  # or "openai" or "anthropic"
#OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
#ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")

# Scraping Settings
REQUEST_DELAY = 2  # seconds between requests
MAX_JOBS_PER_SEARCH = 50

# Database
DB_PATH = "database/jobs.db"

