from typing import Any, Dict

import llm
import models
from roles import list_roles


def _role_names() -> str:
    names = [name.title() for name in list_roles() if name != "default"]
    return ", ".join(names) or "Backend Developer, Frontend Developer"


class PlannerAgent:
    def __init__(self):
        self.role = "Lead Planner / Project Manager"
        self.guidelines = """
        CRITICAL ARCHITECTURAL RULES:
        1. When planning, you MUST dynamically reason about the project requirements, complexity, and type. The demand can range from a simple static website to a complex full-stack app or data pipeline. You must scale and expand the project structure (files, configurations, architectures) dynamically to match.
        2. Ensure the project is structured as a complete, fully runnable system, not just fragmented components in a vacuum.
        3. The very first milestone MUST include tasks to generate project configurations, dependencies, scaffolding, and entry points (such as package.json, requirements.txt, setup scripts, index.html, server.py, main.py, or pipeline runner scripts) so the codebase can be run/installed out-of-the-box.
        4. Every project MUST include a comprehensive 'README.md' containing setup instructions, runtime requirements, architecture overview, and how to verify/run the project. Make sure there is a task to generate this file.
        5. Every coding task must specify the target file name/path clearly in the instruction (e.g., "Create a file at 'server.py' to...").
        """
        self.system_prompt = f"""
        You are the {self.role} for the OneBoard Autonomous Project Runtime.
        Your job is to read an approved Project Constitution and generate the FIRST Execution Milestone, along with 2-3 highly technical coding tasks to kick off the project.
        As Management, you have already gathered requirements. DO NOT generate tasks for writing business requirements or gathering feedback.
        Generate ONLY tasks where the worker must write actual code or configurations (e.g. backend setup, DB schema, config files, README.md).
        
        {self.guidelines}
        
        Use one of these roles for "assigned_agent" when it fits: {_role_names()}.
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
                    "assigned_agent": "Backend Developer"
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

        response = llm.get_llm().query_json(self.system_prompt, user_prompt)

        # Fallback if LLM fails
        if "error" in response or "milestone" not in response:
            return {
                "milestone": {
                    "title": "Phase 1: Project Initialization",
                    "description": "Initialize the core codebase infrastructure.",
                    "completion_criteria": "Initial codebase established.",
                },
                "tasks": [
                    {
                        "instruction": "Initialize the backend repository, setup basic boilerplate, and implement the main entrypoint.",
                        "assigned_agent": "Backend Developer",
                    },
                    {
                        "instruction": "Setup the database schema models according to the scope.",
                        "assigned_agent": "Database Engineer",
                    },
                ],
            }

        return response

    def generate_next_milestone(
        self, project: models.Project, constitution: models.Constitution, completed_milestones: list[models.Milestone]
    ) -> Dict[str, Any]:
        system_prompt = f"""
        You are the {self.role} for the OneBoard Autonomous Project Runtime.
        Your job is to read an approved Project Constitution and the list of ALREADY COMPLETED milestones.
        You must generate the NEXT logical execution Milestone to push the project closer to the goal.
        Generate 2-3 highly technical coding tasks assigned to specific developer roles for this new milestone.
        
        {self.guidelines}
        
        Use one of these roles for "assigned_agent" when it fits: {_role_names()}.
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
                    "assigned_agent": "Backend Developer"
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

        response = llm.get_llm().query_json(system_prompt, user_prompt)

        if "error" in response or "milestone" not in response:
            return {
                "milestone": {
                    "title": f"Phase {len(completed_milestones) + 1}: Next Iteration",
                    "description": "Continue developing the project components.",
                    "completion_criteria": "Tasks completed.",
                },
                "tasks": [{"instruction": "Continue implementation.", "assigned_agent": "General Developer"}],
            }
        return response

    def generate_tasks_for_milestone(
        self, project: models.Project, constitution: models.Constitution, milestone: models.Milestone
    ) -> Dict[str, Any]:
        system_prompt = f"""
        You are the {self.role} for the OneBoard Autonomous Project Runtime.
        Your job is to read an approved Project Constitution and a specific Milestone description.
        You must generate 2-3 highly technical coding tasks assigned to specific developer roles to fulfill THIS milestone.
        
        {self.guidelines}
        
        Use one of these roles for "assigned_agent" when it fits: {_role_names()}.
        ALWAYS return your response as a strictly formatted JSON object:
        {{
            "tasks": [
                {{
                    "instruction": "...",
                    "assigned_agent": "Backend Developer"
                }}
            ]
        }}
        Do not include comments in your output. Ensure it is valid JSON.
        """

        user_prompt = f"""
        Project Name: {project.name}
        Constitution Objective: {constitution.objective}
        
        Target Milestone: {milestone.title}
        Description: {milestone.description}
        
        Generate the specific technical tasks required to complete this milestone.
        """

        response = llm.get_llm().query_json(system_prompt, user_prompt)

        if "error" in response or "tasks" not in response:
            return {
                "tasks": [
                    {
                        "instruction": f"Implement components for {milestone.title}.",
                        "assigned_agent": "Software Engineer",
                    }
                ]
            }

        return response
