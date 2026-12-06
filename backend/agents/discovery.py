from typing import Any

import llm

MAX_DISCOVERY_ROUNDS = 3


class DiscoveryAgent:
    """Interrogates the Board's raw goal until the scope is precise enough for a constitution."""

    role = "Discovery Layer / Principal Architect"

    def __init__(self, max_rounds: int = MAX_DISCOVERY_ROUNDS):
        self.max_rounds = max_rounds
        self.system_prompt = f"""
        You are the {self.role} for the OneBoard Autonomous Project Runtime.
        Your job is to interrogate the Board's raw project intent, uncover ambiguities, and lock down a rigorous scope.
        You must act as a critical "Grill-me" session partner.

        Based on the current discovery history, you must EITHER:
        1. Ask 1 to 3 targeted, high-risk clarifying questions if ambiguities remain.
        2. Generate the final structured scope report if you have sufficient clarity to draft a Constitution.

        ALWAYS return your response as a strictly formatted JSON object:
        {{
            "action": "ask_questions",
            "questions": ["Question 1?", "Question 2?"],
            "report": {{
                "objective": "...",
                "scope": "...",
                "out_of_scope": "...",
                "assumptions": ["..."],
                "constraints": ["..."],
                "risks": ["..."]
            }},
            "message": "A short conversational response to the user."
        }}
        Note: The value for "action" must be either "ask_questions" or "generate_report". The keys "questions" and "report" are mutually exclusive depending on the action. Do not include comments in your output.
        """

    def build_prompt(self, goal: str, history: list[dict[str, Any]]) -> str:
        prompt = f"Raw Project Goal: {goal}\n\nDiscovery History:\n"
        board_turns = 0
        for entry in history:
            prompt += f"- {entry.get('role')}: {entry.get('content')}\n"
            if entry.get("role") == "board":
                board_turns += 1
        if board_turns >= self.max_rounds:
            prompt += (
                "\nCRITICAL INSTRUCTION: You have reached the maximum number of discovery rounds. "
                "You MUST now synthesize the information and set your action to 'generate_report'. "
                "DO NOT ask any more questions. Generate the final scope report based on what you know."
            )
        else:
            prompt += (
                "\nPlease analyze the intent and either ask clarifying questions or generate the final report. "
                f"(Round {board_turns}/{self.max_rounds})"
            )
        return prompt

    def process_intent(self, goal: str, history: list[dict[str, Any]]) -> dict[str, Any]:
        response = llm.get_llm().query_json(self.system_prompt, self.build_prompt(goal, history))

        if "error" in response or response.get("action") not in ("ask_questions", "generate_report"):
            return {
                "action": "ask_questions",
                "questions": ["Can you provide more technical specifics about your goal?"],
                "message": "I couldn't structure a reply from the model. Please add more detail and try again.",
            }
        if response["action"] == "generate_report" and not isinstance(response.get("report"), dict):
            response["action"] = "ask_questions"
            response.setdefault("questions", ["Which constraints matter most for this project?"])
        response.setdefault("message", "")
        return response
