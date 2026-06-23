# Milestone-Driven Autonomous Project Runtime

## 1. Purpose

This document defines the system we are building: a self-hosted, configurable runtime for milestone-driven project execution using multiple role-specific AI agents under strict governance.

The system is not a simple multi-agent chat framework, and it is not a company simulator. It is an execution runtime for real projects where a human board defines the goal, a strategic layer clarifies and ratifies scope, an orchestrator executes approved work, and role-specific agents perform bounded tasks while sharing project state, artifacts, and accountability metadata.

The product must be deployable locally on any machine or in Docker. It must support configurable roles, configurable models, persistent project-scoped memory, and a board-approved execution lifecycle.

## 2. Core Product Idea

The system converts a high-level objective into a formal, ratified project constitution, then executes work milestone by milestone with traceable ownership.

Typical input from the board:

> Build a RAG system for a publishing company.

The system then performs:

1. Discovery and clarification.
2. Strategic interpretation and scope negotiation.
3. Constitution drafting.
4. Board ratification.
5. Execution authorization.
6. Milestone-based orchestration.
7. Artifact production.
8. Review, reporting, and approval for the next cycle.

The board only approves or revises at explicit checkpoints. New work cycles must not start without board approval.

## 3. Design Principles

### 3.1 Board Ownership

The board owns the goal. The board does not manage individual agents. The board sets intent, constraints, priorities, and approval.

### 3.2 Approval Before Execution

No agent execution may begin until the constitution is complete and approved.

### 3.3 Milestone-Driven Work

Execution is always tied to a milestone with defined completion criteria. Agents work until the milestone is satisfied, then stop and report.

### 3.4 Project-Scoped Persistence

Agents retain context, memory, reputation, and artifact history for the duration of a single project. When a new project starts, the project state resets.

### 3.5 Accountability by Default

Every task, decision, artifact, review, and approval must have ownership metadata.

### 3.6 Shared Work Products Over Chat

The system should preserve knowledge in artifacts, decision logs, and workspace files rather than relying on long agent-to-agent conversations.

### 3.7 Role Awareness

Agents should know their role, scope, dependencies, responsibilities, and the existence of other relevant roles.

### 3.8 Controlled Autonomy

Agents may request help, propose sub-agents, or raise feasibility concerns, but the orchestrator controls delegation within approved policy.

### 3.9 No Infinite Work

The system must have clear stop conditions. A cycle ends when milestone criteria are met or the board intervenes.

### 3.10 Local-First Deployment

The runtime should work on a single computer, in Docker, or against a local LAN-accessible LLM endpoint.

## 4. System Hierarchy

The intended hierarchy is:

Board
→ Discovery Layer
→ Strategy Layer
→ Strategic Auditor
→ Project Constitution
→ Board Ratification
→ Execution Token
→ Orchestrator
→ Departments / Roles
→ Agents
→ Tasks / Artifacts / Reviews

### 4.1 Board

The human decision maker.

Responsibilities:
- Define the objective.
- Provide constraints and preferences.
- Answer discovery questions.
- Approve or revise the constitution.
- Approve new work cycles.
- Review milestone outcomes.
- Approve major structural changes.
- Approve agent replacement or removal if necessary.

### 4.2 Discovery Layer

A high-level questioning and scope clarification layer.

Responsibilities:
- Interrogate vague requirements.
- Identify missing constraints.
- Narrow or broaden scope based on board answers.
- Convert informal goals into structured project context.
- Detect contradictions early.

This layer should behave like a senior consultant or principal architect.

### 4.3 Strategy Layer

A higher-order planning layer that converts clarified intent into a structured project plan.

Responsibilities:
- Propose architecture options.
- Define candidate milestones.
- Estimate likely staffing needs.
- Identify feasible models, tools, and workflows.
- Propose execution sequencing.

### 4.4 Strategic Auditor

A critical review layer that challenges the strategy before execution.

Responsibilities:
- Detect contradictions.
- Identify impossible constraints.
- Verify that the plan is internally consistent.
- Push back on unrealistic assumptions.
- Require evidence or tradeoff decisions where needed.

### 4.5 Project Constitution

The approved governing document of the project.

This is the authoritative source for:
- Objective.
- Scope.
- Out-of-scope items.
- Assumptions.
- Constraints.
- Risks.
- Success metrics.
- Milestones.
- Staffing plan.
- Model policy.
- Approval rules.

### 4.6 Board Ratification

The board reviews the constitution and either approves it, rejects it, or revises it.

Only approved constitutions can produce an execution token.

### 4.7 Execution Token

A gating artifact that authorizes the orchestrator to begin work.

If the constitution changes materially, the token is invalidated and re-ratification is required.

### 4.8 Orchestrator

The operational manager.

Responsibilities:
- Read the approved constitution.
- Activate the current milestone.
- Create and assign tasks.
- Request support from other roles.
- Track progress.
- Handle approvals for sub-agent creation.
- Generate status reports.
- Record accountability data.

The orchestrator must not change project strategy or scope independently.

### 4.9 Roles and Agents

Agents are role-specific workers.

Examples:
- Researcher
- Architect
- Backend Engineer
- QA Engineer
- Documentation Agent
- RAG Specialist
- Data Ingestion Agent

Agents are project-scoped, not global. Their state exists for the current project only.

## 5. Project Lifecycle

### Phase 1: Goal Intake

The board provides a high-level goal.

Example:
- Build a RAG system for a publishing company.

### Phase 2: Discovery

The discovery layer asks targeted questions until the objective is sufficiently clear.

Examples:
- Who will use this system?
- How many books or documents are in scope?
- Are the books PDFs, DOCX, scans, or mixed formats?
- Is OCR required?
- Is the system for internal editors, authors, or external users?
- Must it run fully local?
- What latency is acceptable?
- What budget or hardware limits exist?

### Phase 3: Strategy

The strategy layer turns the clarified objective into a draft project plan.

Outputs:
- proposed architecture
- milestones
- staffing requirements
- model recommendations
- risks
- assumptions
- resource estimates

### Phase 4: Audit

The strategic auditor challenges the plan.

Outputs:
- contradictions
- missing assumptions
- risk warnings
- feasibility notes
- recommended tradeoffs

### Phase 5: Constitution Draft

The system merges discovery, strategy, and audit into a formal constitution.

### Phase 6: Board Ratification

The board approves, rejects, or edits the constitution.

### Phase 7: Execution Authorization

After approval, an execution token is created.

### Phase 8: Milestone Execution

The orchestrator activates the first milestone and delegates tasks.

### Phase 9: Review

At milestone completion, the system reports:
- completed work
- deviations
- blockers
- learned lessons
- recommended next actions

The board approves the next cycle before further work begins.

## 6. Milestone Model

Milestones are the core unit of progress.

A milestone must have:
- clear objective
- defined deliverables
- explicit completion criteria
- approval requirements
- owner metadata
- dependency list
- status lifecycle

Example milestone types:
- Requirements Analysis
- Architecture Definition
- Data Ingestion Pipeline
- Retrieval Engine
- Generation Layer
- Evaluation Harness
- Deployment Packaging
- Final Review

### Milestone Statuses
- draft
- under_review
- approved
- active
- blocked
- completed
- rejected
- archived

A milestone ends only when its completion criteria are satisfied or the board stops the cycle.

## 7. Accountability Model

Accountability is a first-class requirement.

Every meaningful entity must have traceability.

### Required ownership fields
- Task owner
- Artifact owner
- Decision owner
- Review owner
- Milestone owner
- Assumption owner
- Risk owner
- Approval owner

### Required logs
- action log
- decision log
- error log
- review log
- handoff log
- blocker log
- approval log

### Accountability goals
- Identify what went wrong.
- Identify who owned the work.
- Identify where the process failed.
- Identify what the system learned.
- Prevent destructive delegation.

## 8. Identity and Role Awareness

Agents must not behave like stateless prompts.

Each agent should have:
- identity
- role
- scope
- manager reference
- teammates reference
- project membership
- reputation or reliability score
- active tasks
- task history
- project memory pointers

Agents must know:
- what they are responsible for
- what they are not responsible for
- who depends on them
- who they depend on
- which other agents exist
- which departments or roles are relevant

## 9. Communication Model

The system should prefer shared artifacts and structured reports over free-form chat.

Recommended communication paths:
- task assignment
- review comments
- milestone reports
- decision documents
- handoff records
- shared workspace updates

Agent-to-agent communication is allowed, but it should usually be mediated by the orchestrator or preserved in artifacts.

## 10. Memory Model

The system needs two distinct memory scopes.

### 10.1 Global Knowledge

Reusable knowledge across projects.

Examples:
- general model behavior
- common architecture patterns
- reusable workflows
- standard validation rules

### 10.2 Project Memory

Project-specific memory.

Examples:
- project goals
- constitution
- assumptions
- architectural decisions
- task history
- artifacts
- reviews
- blockers
- lessons learned

Project memory must reset when a new project begins.

## 11. Approval and Governance Rules

### Board approval rules
- The board approves the constitution.
- The board approves new cycles.
- The board approves major scope changes.
- The board approves firing or replacing agents if the orchestrator recommends it.

### Orchestrator approval rules
- The orchestrator may approve constructive help requests within the constitution.
- The orchestrator may create sub-agents if justified and permitted.
- The orchestrator may not override board decisions.
- The orchestrator may not rewrite the constitution.

### Feasibility escalation
If an agent cannot complete a task or identifies a serious feasibility concern:
1. The agent reports to the orchestrator.
2. The orchestrator routes the concern to the researcher role.
3. The researcher investigates feasibility.
4. Documentation records the finding.
5. The orchestrator summarizes to the board.
6. The board decides whether to continue, revise, or stop.

## 12. Model Routing

The system must support configurable LLM routing by role.

Example mapping:
- Discovery / Strategy: stronger reasoning model
- Auditor: strong reasoning model
- Orchestrator: reliable general model
- Architect: reasoning + planning model
- Engineer: coding model
- QA: coding + critique model
- Documentation: summarization model

The runtime should support local and remote model backends.

Minimum target backend:
- Ollama over LAN

The system should also be compatible with other providers later if the abstraction supports it.

## 13. Deployment Requirements

### Supported deployment modes
- single machine
- Docker container
- LAN-connected compute node
- local workstation with remote LLM endpoint

### Design goal
The user should be able to pull the runtime, configure the project, specify roles and models, and start execution with minimal setup.

### Example deployment flow
1. Pull the runtime.
2. Start the service or container.
3. Connect to an LLM endpoint.
4. Create a new project.
5. Enter a goal.
6. Complete discovery and planning.
7. Approve the constitution.
8. Begin milestone execution.

## 14. Proposed Core Data Model

The following entities should exist from the start.

### Project
Represents a single user-defined initiative.

Fields:
- id
- name
- description
- status
- created_at
- updated_at
- current_milestone
- board_owner

### Constitution
Represents the ratified project law.

Fields:
- id
- project_id
- objective
- scope
- out_of_scope
- assumptions
- constraints
- risks
- success_metrics
- milestones
- staffing_plan
- approved_by
- approved_at
- version
- hash

### Milestone
Represents a bounded execution step.

Fields:
- id
- project_id
- constitution_id
- title
- description
- status
- dependencies
- required_deliverables
- completion_criteria
- owner
- reviewer
- created_at
- completed_at

### Task
Represents a delegated unit of work.

Fields:
- id
- milestone_id
- assigned_agent
- requested_by
- status
- priority
- due_date
- dependencies
- output_artifact_id
- notes

### Decision
Represents a meaningful choice with rationale.

Fields:
- id
- project_id
- owner
- context
- alternatives_considered
- selected_option
- rationale
- evidence
- status
- approved_by

### Artifact
Represents a durable work product.

Fields:
- id
- project_id
- milestone_id
- owner
- type
- path_or_uri
- version
- created_at
- review_status

### Report
Represents a structured update for the board or orchestrator.

Fields:
- id
- project_id
- milestone_id
- author
- summary
- blockers
- risks
- completed_items
- next_steps
- timestamp

### Agent Profile
Represents a persistent project-scoped worker identity.

Fields:
- id
- project_id
- role
- manager
- responsibilities
- prohibited_actions
- reputation
- active_tasks
- history
- memory_pointer
- status

## 15. Runtime Components

### 15.1 UI Layer

A board-facing interface for:
- creating projects
- answering discovery questions
- reviewing constitution drafts
- approving milestones
- viewing progress and reports

### 15.2 API Layer

A backend API for:
- project creation
- constitution management
- milestone lifecycle
- task assignment
- artifact storage
- model routing
- approval workflows

### 15.3 Orchestration Engine

A state machine that manages milestone progression, task assignment, dependency resolution, and reporting.

### 15.4 Memory and Workspace Store

A persistent store for:
- project files
- decisions
- artifacts
- logs
- reviews
- knowledge bases

### 15.5 Model Gateway

A wrapper around LLM providers for:
- routing requests by role
- tracking usage
- standardizing request formats
- supporting local and remote providers

## 16. Suggested Initial Implementation Strategy

Build in layers.

### Layer 1: Governance core
- project creation
- discovery flow
- constitution drafting
- approval flow
- execution token

### Layer 2: Milestone engine
- milestone lifecycle
- task assignment
- completion detection
- reporting

### Layer 3: Workspace and artifacts
- file storage
- decision logs
- report generation
- traceability

### Layer 4: Agent runtime
- role profiles
- task execution
- project-scoped memory
- reputation tracking

### Layer 5: Model routing
- Ollama integration
- role-based model assignment
- fallback handling

### Layer 6: UI and deployment
- board interface
- Docker packaging
- local setup
- LAN support

## 17. Minimum Viable Product

The first version should include:
- one board user
- one discovery layer
- one strategy layer
- one auditor layer
- one orchestrator
- 3 to 5 role-based agents
- project constitution approval
- milestone execution
- artifact creation
- review and reporting
- local deployment
- Ollama compatibility

No unnecessary complexity should be added before the governance model works.

## 18. Explicit Non-Goals for v1

The first version should not require:
- microservices
- distributed clustering
- autonomous endless operation
- global long-term memory across projects
- complex social simulation
- multi-tenant enterprise controls
- external cloud-only infrastructure
- real-time agent chatter as the primary workflow

## 19. Key Risks

### Risk 1: Orchestrator becoming too powerful
Mitigation: hard permission boundaries and board ratification.

### Risk 2: Scope drift
Mitigation: constitution lock and milestone-based execution.

### Risk 3: Infinite planning loops
Mitigation: explicit approval gates and milestone stop conditions.

### Risk 4: Stateless agents
Mitigation: project-scoped memory and persistent agent identity.

### Risk 5: Poor accountability
Mitigation: ownership fields, lineage tracking, and decision logs.

### Risk 6: Overengineering too early
Mitigation: modular monolith first, microservices only after scale demands it.

## 20. Product Definition

A concise definition of the system:

A self-hosted project execution runtime that converts a board-level goal into a ratified project constitution, then executes milestone-driven work through governed role-based agents while maintaining persistent project memory, decision lineage, accountability, and configurable model routing.

## 21. Summary of the Architecture

- The board sets the objective.
- The discovery layer clarifies the objective.
- The strategy layer proposes the plan.
- The auditor challenges the plan.
- The constitution formalizes the plan.
- The board ratifies the constitution.
- The execution token authorizes work.
- The orchestrator runs execution.
- Agents perform role-specific tasks.
- Artifacts and decisions preserve knowledge.
- Milestones define progress.
- The board reviews each cycle before the next one begins.

## 22. Final Statement

This project is best understood as a governance-first autonomous execution runtime. Its value comes from structured planning, ratified scope, project-scoped identity, and accountable milestone-based work, not from free-form agent chatter.

