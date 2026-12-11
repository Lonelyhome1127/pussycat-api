import os
from dotenv import load_dotenv

load_dotenv()

API_KEY     = os.getenv("API_KEY", "")
APP_NAME    = os.getenv("APP_NAME", "pussycat")
APP_VERSION = os.getenv("APP_VERSION", "1.0.0")
MAX_BATCH   = int(os.getenv("MAX_BATCH", "500"))

if not API_KEY:
    raise RuntimeError("API_KEY env var is required")
