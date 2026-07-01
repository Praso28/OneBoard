from typing import List, Dict, Any
import json
from llm import default_llm

class DiscoveryAgent:
    def __init__(self):
        self.role = "Discovery Layer / Principal Architect"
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

    def process_intent(self, goal: str, history: List[Dict[str, Any]]) -> Dict[str, Any]:
        user_prompt = f"Raw Project Goal: {goal}\n\nDiscovery History:\n"
        board_turns = 0
        for entry in history:
            user_prompt += f"- {entry.get('role')}: {entry.get('content')}\n"
            if entry.get('role') == 'board':
                board_turns += 1
        
        if board_turns >= 3:
            user_prompt += "\nCRITICAL INSTRUCTION: You have reached the maximum number of discovery rounds. You MUST now synthesize the information and set your action to 'generate_report'. DO NOT ask any more questions. Generate the final scope report based on what you know."
        else:
            user_prompt += f"\nPlease analyze the intent and either ask clarifying questions or generate the final report. (Round {board_turns}/3)"
        
        response, _ = default_llm.query_json(self.system_prompt, user_prompt)
        
        # Fallback if LLM fails to format JSON correctly
        if "error" in response:
            error_details = response.get("error", "Unknown error")
            return {
                "action": "ask_questions",
                "questions": ["Can you provide more technical specifics about your goal?"],
                "message": f"I encountered an error parsing my thought process: {error_details}. Please provide more details."
            }
        
        return response
