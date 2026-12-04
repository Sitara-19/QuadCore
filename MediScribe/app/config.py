
import os
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

# Gemini API configuration
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = os.getenv(
    "GEMINI_MODEL",
    "gemini-3.5-flash-lite"
)

# Maximum uploaded file size (MB)
MAX_FILE_SIZE_MB = 10
