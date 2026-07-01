from typing import Dict, Any
import models
from database import SessionLocal

class AuditorAgent:
    def __init__(self):
        self.role = "Auditor"
        self.system_prompt = """
        You are the Auditor for the OneBoard Autonomous Project Runtime.
        You take the proposed Project Constitution and Technical Strategy, and you critically audit it.
        You act as an adversarial red-teamer. Point out missing non-functional requirements, security flaws, or unrealistic timelines.
        
        ALWAYS return your response as a strictly formatted JSON object:
        {
            "approved": true,
            "feedback": "Detailed audit report...",
            "required_changes": ["...", "..."]
        }
        """

    def audit_plan(self, constitution: models.Constitution, strategy: Dict[str, Any]) -> Dict[str, Any]:
        user_prompt = f"""
        Constitution Objective: {constitution.objective}
        Scope: {constitution.scope}
        
        Proposed Strategy:
        {strategy}
        
        Please audit this plan. Identify any glaring issues. Set "approved" to false if there are critical blockers.
        """
        
        try:
            db = SessionLocal()
            try:
                config = db.query(models.SystemConfig).filter(models.SystemConfig.role == "Auditor").first()
                if config:
                    from llm import LLMProvider
                    auditor_llm = LLMProvider(model=config.model_name, host=config.endpoint_url)
                else:
                    from llm import default_llm
                    auditor_llm = default_llm
            finally:
                db.close()
                
            response, _ = auditor_llm.query_json(self.system_prompt, user_prompt)
            if "error" in response:
                # FAIL CLOSED: never silently approve on LLM failure — require explicit board review
                return {
                    "approved": False,
                    "feedback": f"Audit could not be completed due to LLM error: {response.get('error', 'unknown')}. Manual board review is required before proceeding.",
                    "required_changes": ["Resolve LLM connectivity issue and re-run the audit."]
                }
            return response
        except Exception as e:
            # FAIL CLOSED: any exception (DB connection, import error, etc.) blocks approval
            return {
                "approved": False,
                "feedback": f"Audit failed due to an internal error: {str(e)}. Manual board review is required.",
                "required_changes": ["Resolve the internal error and re-run the audit."]
            }
