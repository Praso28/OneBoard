"""Manual check that the configured Ollama model returns parseable JSON.

OLLAMA_HOST=http://localhost:11434 python scripts/smoke_llm.py
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from llm import get_llm  # noqa: E402

system = (
    "You are a Discovery Agent. ALWAYS return a strictly formatted JSON object with ONLY these keys: "
    "action (string: ask_questions or generate_report), questions (list of strings), message (string)."
)
user = "Raw Project Goal: build a CRM for a children's hospital. Ask clarifying questions or generate the report."

response = get_llm().query_json(system, user)
print(json.dumps(response, indent=2))
sys.exit(1 if "error" in response else 0)
