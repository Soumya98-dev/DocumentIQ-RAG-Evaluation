from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

MODEL = "gpt-6-luna"
EMBEDDING_MODEL = "text-embedding-3-small"

KNOWLEDGE_BASE_PATH = BASE_DIR / "knowledge-base"
DB_PATH = BASE_DIR / "vector_db"
