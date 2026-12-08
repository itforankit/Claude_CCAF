"""Global configuration and constants."""

import os

MODEL = "claude-haiku-4-5"
MAX_ITERATIONS = 50

# API Configuration
API_PORT = int(os.getenv("API_PORT", 8000))
API_HOST = os.getenv("API_HOST", "0.0.0.0")
DEBUG = os.getenv("DEBUG", "false").lower() == "true"
