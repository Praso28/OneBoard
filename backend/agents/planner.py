import json
from typing import Dict, Any
from llm import default_llm
import models

class PlannerAgent:
    def __init__(self):
        self.role = "Lead Planner / Project Manager"
        self.system_prompt = f"""
        You are the {self.role} for the OneBoard Autonomous Project Runtime.
        Your job is to read an approved Project Constitution and generate the FIRST Execution Milestone, along with 2-3 highly technical coding tasks to kick off the project.
        As Management, you have already gathered requirements. DO NOT generate tasks for writing business requirements or gathering feedback.
        Generate ONLY tasks where the worker must write actual code (e.g. backend setup, frontend component creation).
        
        ALWAYS return your response as a strictly formatted JSON object:
        {{
            "milestone": {{
                "title": "...",
                "description": "...",
                "completion_criteria": "..."
            }},
            "tasks": [
                {{
                    "instruction": "...",
                    "assigned_agent": "Backend Developer" // Or Frontend Developer, Database Engineer, etc.
                }}
            ]
        }}
        Do not include comments in your output. Ensure it is valid JSON.
        """

    def generate_plan(self, project: models.Project, constitution: models.Constitution) -> Dict[str, Any]:
        user_prompt = f"""
        Project Name: {project.name}
        Project Description: {project.description}
        
        Constitution Objective: {constitution.objective}
        Constitution Scope: {constitution.scope}
        
        Please generate the first milestone and 2-3 initial specialized coding tasks.
        """
        
        response = default_llm.query_json(self.system_prompt, user_prompt)
        
        # Fallback if LLM fails
        if "error" in response or "milestone" not in response:
            return {
                "milestone": {
                    "title": "Phase 1: Project Initialization",
                    "description": "Initialize the core codebase infrastructure.",
                    "completion_criteria": "Initial codebase established."
                },
                "tasks": [
                    {
                        "instruction": "Initialize the backend repository, setup basic boilerplate, and implement the main entrypoint.",
                        "assigned_agent": "Backend Developer"
                    },
                    {
                        "instruction": "Setup the database schema models according to the scope.",
                        "assigned_agent": "Database Engineer"
                    }
                ]
            }
        
        return response

    def generate_next_milestone(self, project: models.Project, constitution: models.Constitution, completed_milestones: list[models.Milestone]) -> Dict[str, Any]:
        system_prompt = f"""
        You are the {self.role} for the OneBoard Autonomous Project Runtime.
        Your job is to read an approved Project Constitution and the list of ALREADY COMPLETED milestones.
        You must generate the NEXT logical execution Milestone to push the project closer to the goal.
        Generate 2-3 highly technical coding tasks assigned to specific developer roles for this new milestone.
        
        ALWAYS return your response as a strictly formatted JSON object:
        {{
            "milestone": {{
                "title": "...",
                "description": "...",
                "completion_criteria": "..."
            }},
            "tasks": [
                {{
                    "instruction": "...",
                    "assigned_agent": "Backend Developer" // Or Frontend Developer, etc.
                }}
            ]
        }}
        Do not include comments in your output. Ensure it is valid JSON.
        """
        
        history_text = "\n".join([f"- {m.title}: {m.description}" for m in completed_milestones])
        
        user_prompt = f"""
        Project Name: {project.name}
        Constitution Objective: {constitution.objective}
        
        Completed Milestones so far:
        {history_text if history_text else "None"}
        
        Based on what has already been completed, generate the NEXT milestone and its tasks.
        """
        
        response = default_llm.query_json(system_prompt, user_prompt)
        
        if "error" in response or "milestone" not in response:
            return {
                "milestone": {
                    "title": f"Phase {len(completed_milestones) + 1}: Next Iteration",
                    "description": "Continue developing the project components.",
                    "completion_criteria": "Tasks completed."
                },
                "tasks": [
                    {
                        "instruction": "Continue implementation.",
                        "assigned_agent": "General Developer"
                    }
                ]
            }
        
        return response
