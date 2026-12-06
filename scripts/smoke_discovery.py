"""Manual check of the Discovery agent against the configured Ollama model.

python scripts/smoke_discovery.py "build a RAG for prescriptions"
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from agents.discovery import DiscoveryAgent  # noqa: E402

goal = sys.argv[1] if len(sys.argv) > 1 else "build a RAG for prescriptions"
print(
    json.dumps(
        DiscoveryAgent().process_intent(goal, [{"role": "board", "content": goal}]),
        indent=2,
    )
)
