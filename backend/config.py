import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://oneboard:oneboard_password@localhost:5432/oneboard_v2")
NATS_URL = os.getenv("NATS_URL", "nats://localhost:4222")
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://10.1.1.15:9000")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5-coder:14b")
E2B_API_KEY = os.getenv("E2B_API_KEY", "")
QDRANT_URL = os.getenv("QDRANT_URL", "http://localhost:6333")

ROLE_MODEL_MAP = {
    "Discovery":           "deepseek-r1:32b",
    "Strategy":            "qwen2.5-coder:14b",
    "Auditor":             "qwen2.5-coder:14b",
    "Orchestrator":        "gemma4:31b",
    "Architect":           "qwen2.5-coder:14b",
    "Software Engineer":   "qwen2.5-coder:14b",
    "Backend Developer":   "qwen2.5-coder:14b",
    "Frontend Developer":  "qwen2.5-coder:14b",
    "QA Engineer":         "qwen2.5-coder:14b",
    "Researcher":          "gemma4:31b",
    "Generalist":          "llama3.1:8b",
}

EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "nomic-embed-text:latest")
EMBEDDING_DIMS = int(os.getenv("EMBEDDING_DIMS", "768"))
