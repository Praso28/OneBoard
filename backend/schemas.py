from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime

# --- Project ---
class ProjectBase(BaseModel):
    name: str
    description: Optional[str] = None
    board_owner: Optional[str] = "admin"
    discovery_history: List[Dict[str, Any]] = []

class ProjectCreate(ProjectBase):
    pass

class Project(ProjectBase):
    id: int
    status: str
    created_at: datetime
    updated_at: datetime
    current_milestone_id: Optional[int] = None

    class Config:
        from_attributes = True

class DiscoveryInput(BaseModel):
    message: str

# --- Constitution ---
class ConstitutionBase(BaseModel):
    objective: str
    scope: str
    out_of_scope: str
    assumptions: List[str] = []
    constraints: List[str] = []
    risks: List[str] = []
    success_metrics: List[str] = []
    milestones_plan: List[Dict[str, Any]] = []
    staffing_plan: List[Dict[str, Any]] = []

class ConstitutionCreate(ConstitutionBase):
    project_id: int

class Constitution(ConstitutionBase):
    id: int
    project_id: int
    status: str
    approved_by: Optional[str] = None
    approved_at: Optional[datetime] = None
    version: str

    class Config:
        from_attributes = True

# --- Milestone ---
class MilestoneBase(BaseModel):
    title: str
    description: str
    dependencies: List[int] = []
    required_deliverables: List[str] = []
    completion_criteria: str
    owner: str = "orchestrator"
    reviewer: str = "board"

class MilestoneCreate(MilestoneBase):
    project_id: int
    constitution_id: int

class Milestone(MilestoneBase):
    id: int
    project_id: int
    constitution_id: int
    status: str
    created_at: datetime
    completed_at: Optional[datetime] = None

    class Config:
        from_attributes = True

# --- Task ---
class TaskBase(BaseModel):
    assigned_agent: str
    instruction: str
    priority: str = "normal"

class TaskCreate(TaskBase):
    milestone_id: int

class TaskModel(TaskBase):
    id: int
    milestone_id: int
    requested_by: str
    status: str
    created_at: datetime
    completed_at: Optional[datetime] = None
    output_artifact_id: Optional[int] = None
    notes: Optional[str] = None

    class Config:
        from_attributes = True

# --- Artifact ---
class ArtifactBase(BaseModel):
    owner: str
    type: str
    path_or_uri: str
    content: Optional[str] = None

class ArtifactCreate(ArtifactBase):
    project_id: int
    milestone_id: Optional[int] = None

class Artifact(ArtifactBase):
    id: int
    project_id: int
    milestone_id: Optional[int] = None
    version: str
    created_at: datetime
    review_status: str

    class Config:
        from_attributes = True

class ReviewInput(BaseModel):
    status: str
    comments: Optional[str] = None

# --- System Config ---
class SystemConfigBase(BaseModel):
    role: str
    model_name: str
    endpoint_url: str

class SystemConfigCreate(SystemConfigBase):
    pass

class SystemConfig(SystemConfigBase):
    id: int

    class Config:
        from_attributes = True

