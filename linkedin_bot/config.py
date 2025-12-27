"""
Configuration module for AutoLink Agent.
Loads environment variables and defines system constants.
"""
import os
from dotenv import load_dotenv
from pathlib import Path

# Load environment variables
load_dotenv()

# API Configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")

# Chrome Configuration
CHROME_PROFILE_PATH = os.getenv("CHROME_PROFILE_PATH")

# Content Curation Keywords
KEYWORDS = os.getenv("KEYWORDS", "Geoprocessamento,Monitoramento Ambiental,Python para Engenharia").split(",")
KEYWORDS = [k.strip() for k in KEYWORDS]

# Daily Limits (Safety Caps)
MAX_POSTS_PER_DAY = int(os.getenv("MAX_POSTS_PER_DAY", "1"))
MAX_COMMENTS_PER_DAY = int(os.getenv("MAX_COMMENTS_PER_DAY", "10"))
MAX_LIKES_PER_DAY = int(os.getenv("MAX_LIKES_PER_DAY", "15"))

# Delay Configuration (Stealth)
MIN_DELAY = float(os.getenv("MIN_DELAY", "4.5"))
MAX_DELAY = float(os.getenv("MAX_DELAY", "12.0"))

# Session Settings
MAX_SESSION_DURATION_MINUTES = int(os.getenv("MAX_SESSION_DURATION_MINUTES", "30"))

# Paths
DATA_DIR = Path(__file__).parent / "data"
HISTORY_FILE = DATA_DIR / "history.json"

# LLM Configuration
LLM_MODEL_OPENAI = "gpt-4o"
LLM_MODELS_OLLAMA = ["llama3", "mistral"]

# API Timeouts
DUCKDUCKGO_TIMEOUT = 30  # seconds
LLM_TIMEOUT = 60  # seconds

# Retry Configuration
MAX_RETRIES = 3
RETRY_BACKOFF_INTERVALS = [2, 4, 8]  # seconds

# LinkedIn Limits
LINKEDIN_POST_MAX_LENGTH = 3000  # characters

# Cost Monitoring
OPENAI_DAILY_COST_ALERT = 1.00  # USD
