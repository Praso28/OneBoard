import json
from llm import default_llm

print("Testing fixed query_json with discovery-style prompt...")

system = (
    "You are a Discovery Agent. "
    "ALWAYS return a strictly formatted JSON object with ONLY these keys: "
    "action (string: ask_questions or generate_report), "
    "questions (list of strings, only when action is ask_questions), "
    "message (string). "
    "Do not include any other keys."
)

user = (
    "Raw Project Goal: build a CRM for a hospital named Devils Kids\n\n"
    "Discovery History:\n"
    "- board: build a CRM for a hospital named Devils Kids\n\n"
    "Please analyze the intent and either ask clarifying questions or generate the final report."
)

response = default_llm.query_json(system, user)
print("Response:", json.dumps(response, indent=2))
print("Has error?", "error" in response)
print("Action:", response.get("action"))
