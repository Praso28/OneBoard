from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text, JSON
from sqlalchemy.orm import relationship
import datetime
from database import Base

class Project(Base):
    __tablename__ = "projects"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    description = Column(Text, nullable=True)
    status = Column(String, default="draft") # draft, planning, approved, executing, completed, archived
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)
    current_milestone_id = Column(Integer, nullable=True)
    board_owner = Column(String, default="admin")
    discovery_history = Column(JSON, default=list)
    
    constitutions = relationship("Constitution", back_populates="project", cascade="all, delete-orphan")
    milestones = relationship("Milestone", back_populates="project", cascade="all, delete-orphan")
    artifacts = relationship("Artifact", back_populates="project", cascade="all, delete-orphan")

class Constitution(Base):
    __tablename__ = "constitutions"
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"))
    objective = Column(Text)
    scope = Column(Text)
    out_of_scope = Column(Text)
    assumptions = Column(JSON)
    constraints = Column(JSON)
    risks = Column(JSON)
    success_metrics = Column(JSON)
    milestones_plan = Column(JSON)
    staffing_plan = Column(JSON)
    approved_by = Column(String, nullable=True)
    approved_at = Column(DateTime, nullable=True)
    version = Column(String, default="1.0")
    status = Column(String, default="draft") # draft, auditing, approved, rejected
    
    project = relationship("Project", back_populates="constitutions")

class Milestone(Base):
    __tablename__ = "milestones"
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"))
    constitution_id = Column(Integer, ForeignKey("constitutions.id"))
    title = Column(String)
    description = Column(Text)
    status = Column(String, default="draft") # draft, under_review, approved, active, blocked, completed, rejected, archived
    dependencies = Column(JSON, default=list)
    required_deliverables = Column(JSON, default=list)
    completion_criteria = Column(Text)
    owner = Column(String, default="orchestrator")
    reviewer = Column(String, default="board")
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)

    project = relationship("Project", back_populates="milestones")
    tasks = relationship("Task", back_populates="milestone", cascade="all, delete-orphan")
    artifacts = relationship("Artifact", back_populates="milestone", cascade="all, delete-orphan")

class Task(Base):
    __tablename__ = "tasks"
    id = Column(Integer, primary_key=True, index=True)
    milestone_id = Column(Integer, ForeignKey("milestones.id"))
    assigned_agent = Column(String)
    requested_by = Column(String, default="orchestrator")
    instruction = Column(Text)
    status = Column(String, default="pending") # pending, running, completed, failed
    priority = Column(String, default="normal")
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
    output_artifact_id = Column(Integer, nullable=True)
    notes = Column(Text, nullable=True)
    token_usage = Column(JSON, default=dict)

    milestone = relationship("Milestone", back_populates="tasks")

class Decision(Base):
    __tablename__ = "decisions"
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"))
    owner = Column(String)
    context = Column(Text)
    alternatives_considered = Column(JSON)
    selected_option = Column(Text)
    rationale = Column(Text)
    evidence = Column(Text)
    status = Column(String, default="proposed") # proposed, approved, rejected
    approved_by = Column(String, nullable=True)

class Artifact(Base):
    __tablename__ = "artifacts"
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"))
    milestone_id = Column(Integer, ForeignKey("milestones.id"), nullable=True)
    owner = Column(String)
    type = Column(String)
    path_or_uri = Column(String)
    content = Column(Text, nullable=True) # Optional inline content
    embedding = Column(Text, nullable=True)
    version = Column(String, default="1.0")
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    review_status = Column(String, default="pending") # pending, approved, rejected

    project = relationship("Project", back_populates="artifacts")
    milestone = relationship("Milestone", back_populates="artifacts")

class CodeChunk(Base):
    __tablename__ = "code_chunks"
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"))
    file_path = Column(String)
    chunk_index = Column(Integer)
    content = Column(Text)
    embedding = Column(Text, nullable=True)

class Report(Base):
    __tablename__ = "reports"
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"))
    milestone_id = Column(Integer, ForeignKey("milestones.id"))
    author = Column(String, default="orchestrator")
    summary = Column(Text)
    blockers = Column(JSON)
    risks = Column(JSON)
    completed_items = Column(JSON)
    next_steps = Column(Text)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)

class AgentAccountabilityLog(Base):
    __tablename__ = "agent_accountability_logs"
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"))
    agent_id = Column(String)
    role = Column(String)
    action_type = Column(String) # Decision, Report, Handoff, Escalation
    context = Column(Text)
    details = Column(JSON, default=dict)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)

class AgentProfile(Base):
    __tablename__ = "agent_profiles"
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"))
    role = Column(String)
    manager = Column(String, default="orchestrator")
    responsibilities = Column(JSON)
    prohibited_actions = Column(JSON)
    reputation = Column(Integer, default=100)
    status = Column(String, default="active")

class SystemConfig(Base):
    __tablename__ = "system_configs"
    id = Column(Integer, primary_key=True, index=True)
    role = Column(String, index=True, unique=True)
    model_name = Column(String, default="gemma4:latest")
    endpoint_url = Column(String, default="http://10.1.1.15:9000")

class ProjectEvent(Base):
    __tablename__ = "project_events"
    id = Column(Integer, primary_key=True)
    project_id = Column(Integer, ForeignKey("projects.id"))
    agent_id = Column(String)
    role = Column(String)
    content = Column(Text)
    type = Column(String, default="info")
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)

