from typing import Dict, Any
import models
from database import SessionLocal

class StrategyAgent:
    def __init__(self):
        self.role = "Strategy"
        self.system_prompt = """
        You are the Strategy Architect for the OneBoard Autonomous Project Runtime.
        Your job is to read the Project Constitution and define the technical architecture, tech stack, and design patterns.
        
        ALWAYS return your response as a strictly formatted JSON object:
        {
            "architecture_decisions": "...",
            "tech_stack": ["react", "fastapi", "postgres"],
            "data_models_overview": "..."
        }
        """

    def design_architecture(self, constitution: models.Constitution) -> Dict[str, Any]:
        user_prompt = f"""
        Constitution Objective: {constitution.objective}
        Scope: {constitution.scope}
        Constraints: {constitution.constraints}
        
        Please generate the high-level technical strategy.
        """
        
        db = SessionLocal()
        try:
            config = db.query(models.SystemConfig).filter(models.SystemConfig.role == "Strategy").first()
            if config:
                from llm import LLMProvider
                worker_llm = LLMProvider(model=config.model_name, host=config.endpoint_url)
            else:
                from llm import default_llm
                worker_llm = default_llm
        finally:
            db.close()
            
        response, _ = worker_llm.query_json(self.system_prompt, user_prompt)
        if "error" in response:
            return {
                "architecture_decisions": "Default MVC Architecture",
                "tech_stack": ["Python", "FastAPI"],
                "data_models_overview": "Standard relational schema"
            }
        return response

    def revise_architecture(self, constitution: models.Constitution, previous_strategy: Dict[str, Any], auditor_feedback: str) -> Dict[str, Any]:
        user_prompt = f"""
        Constitution Objective: {constitution.objective}
        Scope: {constitution.scope}
        Constraints: {constitution.constraints}
        
        Your previous architecture strategy was REJECTED by the Auditor.
        Previous Strategy:
        {previous_strategy}
        
        Auditor Feedback:
        {auditor_feedback}
        
        Please revise the high-level technical strategy to resolve all of the Auditor's concerns. DO NOT argue with the Auditor. Adjust the architecture to satisfy their security, feasibility, or logic requirements.
        """
        
        db = SessionLocal()
        try:
            config = db.query(models.SystemConfig).filter(models.SystemConfig.role == "Strategy").first()
            if config:
                from llm import LLMProvider
                worker_llm = LLMProvider(model=config.model_name, host=config.endpoint_url)
            else:
                from llm import default_llm
                worker_llm = default_llm
        finally:
            db.close()
            
        response, _ = worker_llm.query_json(self.system_prompt, user_prompt)
        if "error" in response:
            return previous_strategy
        return response
