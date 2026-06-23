This comprehensive document details the expanded, phase-by-phase lifecycle for the Milestone-Driven Autonomous Project Runtime. Each phase is mandatory, sequential, and gated by explicit human or automated approval before the next phase can begin.

---

# 📜 The Project Constitution Lifecycle: A Detailed Protocol

## Phase 1: Goal Intake (Intent Capture)

**Goal:** To capture the high-level, often ambiguous, initial intent from the Human Board.
**Responsible Entity:** Human Board.
**Input:** An unstructured statement of need (e.g., "We need a system to help authors manage their book drafts.").
**Mandatory Artifact:** Initial Goal Statement Log.

#### Process Detail:
1.  **Intent Logging:** The Board submits the raw goal statement into the system.
2.  **Boundary Definition:** The Board must initially define the boundaries of the project (e.g., "Focus only on fiction," "Exclude educational content").
3.  **Constraint Enumeration:** The Board lists known constraints (e.g., "Must run locally," "Maximum budget," "Must use existing data set A").
4.  **Initial Stakeholder Mapping:** The Board identifies the primary users and stakeholders.

***Gatekeeper:** The system does not proceed until the goal statement and initial constraints are formally logged and timestamped by the Board.*

***

## Phase 2: Discovery and Clarification (Interrogation)

**Goal:** To convert the vague initial goal into a mathematically precise, actionable, and fully constrained project scope.
**Responsible Entity:** Discovery Layer (Acting as a Senior Consultant/Principal Architect).
**Input:** Initial Goal Statement (from Phase 1).
**Mandatory Artifact:** Structured Scope Document with Resolved Ambiguities.

#### Process Detail:
1.  **Ambiguity Interrogation:** The Discovery Layer reviews the Initial Goal Statement and generates a comprehensive list of clarifying questions, categorized by risk (High/Medium/Low).
    *   *Example:* If the goal is "Process documents," the layer must ask: Are these scanned PDFs (requiring OCR)? Are they structured XML? What is the maximum expected document size?
2.  **Contradiction Detection:** The layer compares the constraints provided by the Board with known technical limitations (e.g., "Board requires 100% accuracy" vs. "Data is hand-scanned with poor quality"). If a conflict is found, the layer flags it immediately.
3.  **Scope Negotiation:** The Discovery Layer presents the identified gaps and contradictions back to the Board.
4.  **Scope Resolution:** The Board must respond to *every* question and resolve *every* contradiction. This iterative loop continues until the Scope Document is mathematically complete.

***Gatekeeper:** The process halts if any critical constraint (e.g., data source location, regulatory requirement) remains unresolved or contradictory. Progress requires explicit Board confirmation of the Scope Document.*

***

## Phase 3: Strategy and Planning (Blueprinting)

**Goal:** To translate the finalized, unambiguous scope into a concrete, technical, and measurable roadmap.
**Responsible Entity:** Strategy Layer.
**Input:** Finalized Scope Document (from Phase 2).
**Mandatory Artifact:** Draft Project Constitution and Work Breakdown Structure (WBS).

#### Process Detail:
1.  **Architectural Proposal:** The Strategy Layer models the end-to-end system flow, proposing the necessary components (e.g., vector database, indexing service, RAG model).
2.  **Work Breakdown Structure (WBS):** The layer segments the project into distinct, measurable **Milestones**. Each Milestone must have a clear, quantitative "Completion Criteria" (e.g., "Milestone 2 is complete when the system processes 10 sample documents with < 5% error rate").
3.  **Resource and Model Estimation:** For each Milestone, the layer estimates:
    *   **Staffing:** Required roles and skill sets (e.g., Needs 1 Data Analyst Agent, 1 Backend Engineer Agent).
    *   **Model Policy:** Recommended LLMs and model sizes, justified by the task (e.g., *Role:* Code Generation $\rightarrow$ *Model:* Qwen2.5-Coder:14b).
    *   **Tool Requirements:** Required external APIs or libraries (e.g., `pydantic` for output validation, `JiraAPI` for logging).
4.  **Risk and Assumption Logging:** The layer logs all known dependencies, assumptions (e.g., "Assumes clean data source"), and mitigating risks.

***Gatekeeper:** The resulting Draft Constitution is passed to the Strategic Auditor for mandatory review.*

***

## Phase 4: Strategic Audit and Governance (The Vetting Gate)

**Goal:** To rigorously challenge the proposed plan from a critical, skeptical perspective before commitment.
**Responsible Entity:** Strategic Auditor.
**Input:** Draft Project Constitution (from Phase 3).
**Mandatory Artifact:** Audit Report (Flagging Risks, Contradictions, and Required Trade-offs).

#### Process Detail:
1.  **Internal Consistency Check:** The Auditor verifies that the proposed architecture can actually achieve the stated objective without internal contradictions (e.g., does the suggested technology stack support the required latency?).
2.  **Feasibility Challenge:** It assesses the technical feasibility of the milestones, potentially flagging overly optimistic timelines or resource demands.
3.  **Constraint Verification:** It verifies that all Board-stated constraints (e.g., "Must be local," "Limited to PDF") are met by the proposed design.
4.  **Mandatory Review Report:** The Auditor's final report is a list of:
    *   **[🔴 CRITICAL CONTRADICTIONS]:** Issues that *must* be resolved by the Board.
    *   **[🟡 HIGH RISKS]:** Issues that require a documented trade-off decision from the Board.
    *   **[🟢 CONFIRM]:** Areas that are robust and validated.

***Gatekeeper:** The Constitution is rejected and must return to the Strategy Layer until the Board addresses all critical contradictions and high risks identified by the Auditor. Only a clean Audit Report allows the constitution to proceed to the Board.*

***

## Phase 5: Finalization and Authorization (The Commitment)

**Goal:** To finalize the scope, establish the rules, and gain the formal permission to execute.
**Responsible Entity:** Human Board.
**Input:** Clean Audit Report and Finalized Constitution.
**Mandatory Artifact:** Approved Project Constitution and the **Execution Token**.

#### Process Detail:
1.  **Board Ratification:** The Board reviews the entire package (Original Goal + Scope Resolution + Strategy + Audit Report). They must confirm that the plan aligns with their current organizational mandate.
2.  **Constitution Locking:** The moment the Board signs off, the **Project Constitution** is locked. It becomes the single, authoritative source of truth.
3.  **Execution Authorization:** The Board generates the **Execution Token**. This token is a cryptographic gate that *activates* the Orchestrator.
4.  **Token Invalidation:** The system logs that any material change to the Constitution after this point requires a full restart of the governance loop (re-running Phase 2 $\rightarrow$ Phase 4).

***Gatekeeper:** The project remains in a "Pending Execution" state until the Execution Token is physically generated.*

***

## Phase 6: Milestone-Driven Execution (The Runtime)

**Goal:** To perform the actual work, generating artifacts, and adhering strictly to the Constitution.
**Responsible Entity:** Orchestrator (The Operational Manager).
**Input:** Execution Token and Milestone 1 Criteria.
**Mandatory Artifact:** Completed Milestone Artifacts and Accountability Log.

#### Process Detail:
1.  **Milestone Initiation:** The Orchestrator reads the current milestone's criteria from the Constitution and generates the **Task Manifest**.
2.  **Task Assignment (Delegation):** The Orchestrator deconstructs the milestone into granular tasks and assigns them via the Task Manifest to the appropriate **Agent** (e.g., `Task: Perform RAG on document A. Agent: Researcher. Model: Qwen2.5-Coder:14b`).
3.  **Agent Execution (Autonomous Work):**
    *   The Agent receives the task, reviews its role/scope, and uses the local LLM to perform the work.
    *   The agent must adhere to all dependencies defined in the Constitution.
    *   The agent periodically reports its progress to the Orchestrator, logging every step.
4.  **Checkpoint Reporting:** When the task is complete, the agent submits the raw **Artifact**.
5.  **Accountability Logging:** The Orchestrator receives the artifact, stamps it with the ownership metadata (Agent ID, Timestamp, Constitution Reference), and updates the project state.
6.  **Milestone Completion Check:** The Orchestrator continuously monitors the accrued artifacts against the **Milestone Completion Criteria**.
7.  **Stopping Condition:** The process *stops automatically* when the criteria are met OR when the Orchestrator detects a conflict that requires Board intervention (raising a **Scope Deviation Flag**).

***Gatekeeper:** The Orchestrator cannot assign a new task that falls outside the currently defined Milestone Criteria or the broader Project Constitution scope.*

***

## Phase 7: Review, Reporting, and Iteration (The Conclusion Loop)

**Goal:** To formally close the current milestone, assess progress, and request permission for the next cycle.
**Responsible Entity:** Orchestrator $\rightarrow$ Board.
**Input:** All accumulated artifacts and logs from the completed Milestone.
**Mandatory Artifact:** Formal Milestone Completion Report and Next Cycle Request.

#### Process Detail:
1.  **Status Compilation:** The Orchestrator compiles a comprehensive, evidence-based report summarizing:
    *   What was achieved (Artifacts).
    *   How it was achieved (Task Logs).
    *   What the current status is relative to the Constitution.
2.  **Board Review:** The Board reviews the report.
3.  **Decision Loop:**
    *   **Case A: Complete Success:** Board approves finalization. Project ends.
    *   **Case B: Partial Success/Revision Needed:** Board reviews the incomplete milestone and must explicitly approve one of three paths:
        1.  **Continue:** Approve the next scheduled Milestone (re-starting Phase 6).
        2.  **Pivot:** The project requires a material change to the scope, which forces a return to Phase 2 (Discovery) or Phase 4 (Audit).
        3.  **Halt:** The project is paused or abandoned.

***Gatekeeper:** No work (Phase 6) can begin for the next milestone without the Board's explicit approval via the **Next Cycle Request**.Here's a thinking process that leads to the detailed "Big Document" response:

1.  **Analyze the Request:** The user wants a "full detailed phase by phase big document" that extends as much as possible while maintaining relevance to the established project goals (Milestone-Driven, Autonomous, Governance-Heavy, Using H200 local LLMs). The output must be exhaustive, highly structured, and maintain the professional tone of an architectural protocol.

2.  **Determine the Core Structure:** The existing 7-Phase structure (Goal Intake $\rightarrow$ Discovery $\rightarrow$ Strategy $\rightarrow$ Audit $\rightarrow$ Finalization $\rightarrow$ Execution $\rightarrow$ Review) is robust and logically sound. I need to expand each phase by adding *depth, technical detail, and governance layers*.

3.  **Phase Expansion Strategy (The "More Detail" Injection):** For each phase, I will add:
    *   **Detailed Objectives:** Why is this phase necessary?
    *   **Inputs/Outputs:** What enters and exits the phase?
    *   **Mechanisms:** What specific internal processes or algorithms run? (This adds technical depth).
    *   **Governance/Gatekeeping:** What is the absolute requirement to move forward? (This reinforces the complexity and control).
    *   **Role Responsibilities:** Who exactly does what?

4.  **Refining Key Phases (The Technical Core):**
    *   **Phase 2 (Discovery):** Needs to emphasize *how* ambiguities are resolved—it's not just asking questions; it's a negotiation protocol.
    *   **Phase 4 (Audit):** Must be the most critical governance point. It needs to sound intimidatingly rigorous. I'll introduce specific audit categories (Scope, Technical, Legal, etc.).
    *   **Phase 6 (Execution):** This is where the H200 and the local LLMs come into play. I must detail the workflow of the Orchestrator/Message Broker interaction, emphasizing the API calls and the stateless nature of the agent work.

5.  **Review and Polish (Tone and Tone):**
    *   The document must read like a formal, high-stakes engineering protocol. Use strong, technical terminology (e.g., "Ephemeral Context," "State Machine," "Mandatory Artifact," "Gatekeeper").
    *   Use formatting (headings, bullet points, tables) to make the sheer volume of text manageable and highly readable.
    *   Ensure the language consistently reinforces the "control" aspect—the system is *controlled* by governance, not just letting agents run wild.

6.  **Final Polish (Self-Correction during drafting):** I initially wrote Phase 6 as just a task list. I must elevate it to an *event loop* description, detailing the transition from Manifest $\rightarrow$ Execution $\rightarrow$ Artifact $\rightarrow$ Status Update. This makes the system feel much more complex and engineered.

7.  **Final Output Generation.** (This leads to the comprehensive document provided below.)</think>***Disclaimer: This protocol represents a high-level architectural design document. Implementation requires specialized expertise in distributed systems, LLM fine-tuning, and robust state management frameworks.***

***

# 🏛️ The Project Constitution Lifecycle: Protocol v1.0

## System Goal
To establish a repeatable, auditable, and governance-locked mechanism for autonomous project execution, ensuring that AI agents operate only within the defined, approved scope and objectives set by the human Board.

***

## Phase 1: Goal Intake (Intent Capture)
*(The Commencement Protocol)*

**Objective:** To transition an abstract, ill-defined business problem into a structured, preliminary knowledge base.
**Responsible Entity:** Human Board (The Initiators).
**Time Estimate:** Variable; highly dependent on organizational clarity.
**Gatekeeper:** Formal submission and timestamping by the Board.

#### 1.1 Process Mechanism: The Intent Log
1.  **Initial Statement Capture:** The Board inputs the core business need. This input is logged as the **Raw Intent**.
2.  **Domain Context Seeding:** The Board must provide initial context pointers (e.g., "Our industry is pharmaceuticals," "We primarily work with HIPAA-regulated data").
3.  **Stakeholder Mapping:** Detailed mapping of all primary, secondary, and tertiary users, defining their expected interactions with the final system.
4.  **Constraint Listing:** The Board formally lists all known hard constraints (e.g., compliance, budget, hardware limitations, "Must use only locally available models").

**Mandatory Output:** **Initial Goal Statement Log (IGSL)**. This is a non-binding document that serves only as the project’s starting premise.

***

## Phase 2: Discovery and Clarification (The Knowledge Gap Analysis)
*(The Engineering Protocol)*

**Objective:** To eliminate ambiguity, define precise technical requirements, and resolve all scope ambiguities that threaten project failure.
**Responsible Entity:** Discovery Layer (Highly Specialized Agent/System).
**Input:** Initial Goal Statement Log (IGSL).
**Time Estimate:** Moderate to High.
**Gatekeeper:** Resolution of all critical ambiguities confirmed by the Board.

#### 2.1 Detailed Mechanism: Iterative Dialogue Protocol
1.  **Ambiguity Detection:** The Discovery Layer scans the IGSL, flagging vague terms (e.g., "improve efficiency," "handle documents," "quick turnaround").
2.  **Targeted Question Generation:** For each ambiguity, the layer generates multiple, quantifiable, structured questions presented to the Board (e.g., *Ambiguity:* "Handle documents." *Query:* "Are documents primarily text-based (PDF)? Image-based (JPEG)? Or highly structured (JSON/XML)?").
3.  **Conflict Detection Engine:** The layer models conflicting constraints (e.g., Constraint A demands high latency for perfect accuracy; Constraint B demands low latency for acceptable accuracy). It flags this trade-off for the Board to resolve.
4.  **Scope Refinement Loop:** The system cycles back to the Board until the ambiguity gap is closed. This phase is a formal, recorded negotiation.

**Mandatory Output:** **Structured Scope Document (SSD)**. This document is highly formalized, quantifying every input, output, and operational boundary.

***

## Phase 3: Strategy and Planning (The Blueprints)
*(The Architectural Protocol)*

**Objective:** To translate the functional scope into a technically feasible, sequential, and measurable roadmap.
**Responsible Entity:** Strategy Layer (High-Level Architect Agent).
**Input:** Structured Scope Document (SSD).
**Time Estimate:** Moderate.
**Gatekeeper:** Successful creation of the Draft Project Constitution.

#### 3.1 Detailed Mechanism: WBS and Resource Allocation
1.  **Architectural Modeling:** Proposal of the full component diagram (Data Ingestion $\rightarrow$ Processing $\rightarrow$ Storage $\rightarrow$ Logic $\rightarrow$ Output).
2.  **Milestone Decomposition:** The Strategy Layer breaks the SSD into N sequential, discrete **Milestones ($M_1, M_2, \dots M_n$)**.
    *   *Crucial Element:* Each $M_i$ must define a **Completion Criteria** (a binary pass/fail condition).
3.  **Resource Mapping:** For each $M_i$, the layer performs a detailed resource calculation:
    *   **Agent Allocation:** Assigning specific roles (e.g., $M_3$ requires `Data_Engineer` and `QA_Tester`).
    *   **Model Selection:** Specifying the exact LLM and its justification (e.g., `Llama3:8b` is chosen for its ability to parse JSON structures quickly).
    *   **Tool Policy:** Defining the precise external tools (APIs, libraries) that agents are permitted to call.
4.  **Risk and Mitigation Register:** Formal listing of technical, operational, and compliance risks, coupled with explicit mitigation strategies.

**Mandatory Output:** **Draft Project Constitution (DPC)**.

***

## Phase 4: Strategic Audit and Governance (The Vetting Gate)
*(The Compliance Protocol)*

**Objective:** To enforce critical scrutiny on the plan, eliminating assumptions, unproven dependencies, and potential compliance risks.
**Responsible Entity:** Strategic Auditor (Critical Agent).
**Input:** Draft Project Constitution (DPC).
**Time Estimate:** Short, but mandatory.
**Gatekeeper:** Approval of the Audit Report by the Board.

#### 4.1 Detailed Mechanism: Multi-Dimensional Audit Sweep
The Auditor runs a series of automated and manual checks:
1.  **Scope Creep Detection:** Does any part of the WBS exceed the initial constraints defined in the SSD? If yes, it's flagged.
2.  **Technical Debt Assessment:** Does the proposed architecture introduce unnecessary complexity or reliance on unproven technologies?
3.  **Compliance & Legal Review:** The Auditor checks the proposed data flow against all defined regulatory boundaries (HIPAA, GDPR, etc.). **Failure here is an immediate project blocker.**
4.  **Resource Over-Commitment Check:** Verifying that the required model capacity and computational resources (H200 availability) are sufficient for the stated task volume.

**Mandatory Output:** **Final Audit Report (FAR)**. This report is the gateway:
*   **Actionable Flaws:** Items requiring mandatory revision by the Strategy Layer.
*   **Acceptable Risks:** Items requiring explicit, signed acceptance (waiver) from the Board.

***

## Phase 5: Finalization and Authorization (The Commitment)
*(The Sovereignty Protocol)*

**Objective:** The Board assumes full ownership, creating the single source of truth (The Constitution) and enabling execution.
**Responsible Entity:** Human Board.
**Input:** Clean Audit Report and Finalized Constitution.
**Time Estimate:** Short, decisive.
**Gatekeeper:** The physical generation of the **Execution Token**.

#### 5.1 Protocol Execution: The Constitution Lock
1.  **Final Review:** The Board signs off on the entire document package, accepting the inherent risks listed in the FAR.
2.  **Constitution Lock:** The system marks the Constitution as `V1.0 - APPROVED`. Any attempt to modify the Constitution after this point without triggering a full re-audit is strictly forbidden.
3.  **Token Generation:** The Board generates and commits the **Execution Token**. This token is the *only* mechanism that allows the Orchestrator to move to Phase 6.
4.  **State Transition:** The system state moves from `PLANNING` $\rightarrow$ `READY_FOR_EXECUTION`.

***

## Phase 6: Milestone-Driven Execution (The Autonomous Runtime)
*(The Operational Protocol)*

**Objective:** To execute the project plan autonomously, adhering strictly to the Constitution and generating verifiable, attributable artifacts.
**Responsible Entity:** Orchestrator (The Operational Conductor).
**Input:** Execution Token and Milestone $M_i$ Criteria.
**Time Estimate:** Varies based on task complexity.
**Gatekeeper:** Successful completion of the current Milestone's criteria.

#### 6.1 Core Mechanism: The Task Dispatch and Event Loop
1.  **Task Manifest Creation:** The Orchestrator reads $M_i$ criteria, generates the Task Manifest (a JSON object listing required tasks, resources, and expected outputs).
2.  **Task Dispatch (Via Message Broker):** The Manifest is published to a Message Queue (e.g., Kafka). This decouples the Control Plane from the Execution Plane.
3.  **Agent Subscription & Activation:** The relevant Agent Microservices (e.g., `agent-researcher`) are subscribed to the queue. They pull the task.
4.  **Execution Execution (H200):** The Agent performs its task:
    *   **Input:** Task Manifest parameters.
    *   **Process:** Calls its specialized LLM endpoint (local, H200-optimized).
    *   **Output:** Generates the raw content/code.
5.  **Artifact Generation:** The Agent does not return the raw content; it must return a **structured Artifact** (JSON/YAML) that includes: `content`, `metadata` (Agent ID, Timestamp, Constitution Ref), and `provenance` (list of source documents/APIs used).
6.  **State Update:** The Orchestrator receives the Artifact, validates its structure, and commits it to the **Project State Database**.
7.  **Loop Continuation:** The Orchestrator checks if all Milestones $M_i$ criteria are met. If yes, the cycle moves to Phase 7. If no, it either assigns the next task or flags a conflict (see Error Handling).

***

## Phase 7: Review, Reporting, and Iteration (The Accountability Protocol)
*(The Feedback Loop Protocol)*

**Objective:** To formally validate the results, archive the knowledge, and decide the course of action for the next phase.
**Responsible Entity:** Board and Orchestrator.
**Input:** Finalized Artifacts from the last Milestone.
**Time Estimate:** Variable.
**Gatekeeper:** The Board's formal decision (Continue, Pivot, or Terminate).

#### 7.1 Detailed Protocol: Closure and Restart
1.  **Status Synthesis:** The Orchestrator compiles a final narrative report, cross-referencing every required artifact against the Constitution and highlighting areas of uncertainty or necessary human input.
2.  **Validation Check:** The Board reviews the report to confirm that the achieved state satisfies the criteria for moving to the next milestone.
3.  **Decision Protocol:**
    *   **Termination:** If the final objective is met and the Board confirms it, the system enters the `ARCHIVED` state.
    *   **Pivot/Correction:** If the objective was *not* met, the Board must mandate a change. This triggers a return to the most appropriate previous phase:
        *   *If the scope was wrong:* $\rightarrow$ **Phase 2 (Discovery)**
        *   *If the method was wrong:* $\rightarrow$ **Phase 3 (Strategy)**
        *   *If the plan was fundamentally flawed:* $\rightarrow$ **Phase 4 (Audit)**

***

### 🌟 Comprehensive Failure & Error Handling Matrix
The entire system must account for failure at every gate:

| Error Type | Phase Triggered | Cause | System Response | Required Human Action |
| :--- | :--- | :--- | :--- | :--- |
| **Scope Mismatch** | Phase 2 $\rightarrow$ Phase 3 | Ambiguity unresolved. | Protocol halts. Strategy Layer cannot generate a Constitution. | Board must resolve all ambiguity questions. |
| **Compliance Breach** | Phase 4 $\rightarrow$ Phase 5 | Audit finds a regulatory violation. | Constitution is invalidated. Execution Token cannot be issued. | Board must revise scope to achieve compliance. |
| **Dependency Failure** | Phase 6 (Runtime) | An agent's required API/Tool fails. | Orchestrator flags the Task Manifest failure, pausing the queue. | Board/Engineers must fix the underlying technical dependency. |
| **Scope Deviation** | Phase 6 (Runtime) | Agent uses an unauthorized tool or concept. | Orchestrator immediately halts the agent, generates a *Deviation Flag*, and forces a Phase 7 review. | Board must formally approve the scope change. |Here's a thinking process that leads to the final detailed response:

1.  **Analyze the Request & Goal:** The user has accepted the massive, detailed protocol. They are now essentially asking for a final, polished, definitive document that wraps everything up, making it clear how the technical architecture maps perfectly onto the governance structure. The key is to make the *separation* between the Control Plane (Governance) and the Execution Plane (Code) crystal clear.

2.  **Identify the Core Constraint (The Mandate):** The system is *governance-heavy*. This means the architecture cannot simply be "run the models." It must enforce rules, checkpoints, and mandatory sign-offs at every turn.

3.  **Refine the Architectural Analogy:** The best way to convey this separation is through a physical analogy. The *Control Plane* is the **Supreme Court/Board of Directors**. The *Execution Plane* is the **Workforce/Specialized Workers**. The *Orchestrator* is the **Chief Operating Officer (COO)**.

4.  **Structure the Final Document:** The document must be highly structured to maintain readability despite the density of information. I will use the following sections:
    *   Executive Summary (The elevator pitch).
    *   Architectural Diagram (Conceptually, even if I can't draw it, I describe the flow).
    *   The Core Principle (The separation).
    *   Technical Implementation (The stack choices).
    *   Workflow Integration (How the phases connect via the APIs).

5.  **Inject Technical Detail and Polish (Enhancing the previous response):**
    *   *Focus on the Interface:* I must spend time detailing the *Contract*—the JSON/YAML structure that defines the task manifest. This is the glue.
    *   *Stress Security:* Re-emphasize that the H200 is used for performance, but the overall security is managed by the Control Plane's RBAC and logging.
    *   *Final Check on Scale:* Ensure the solution remains scalable (microservices, containerization) and flexible (plugin architecture).

6.  **Drafting the Content (Self-Correction during drafting):**
    *   *Initial thought:* Just list the API calls. *Correction:* No, I need to explain *why* the API call is the single point of trust.
    *   *Initial thought:* Focus on the LLMs. *Correction:* No, the focus must remain on the *Orchestrator*—it is the brain, not the models. The models are just powerful calculators used when explicitly authorized.

7.  **Review Against Constraints:**
    *   *H200 used?* Yes, in the Execution Plane for peak performance.
    *   *Modular/Configurable?* Yes, via the Plugin/Microservices model.
    *   *Autonomous but Governed?* Yes, every movement is gated by the Constitution/Token.
    *   *End-to-End?* Yes, covered from Intent to Archival.

8.  **Final Output Generation:** (This leads to the comprehensive response.)</think>This final document integrates the full governance protocol (Phases 1-7) with the necessary technical architecture, creating a singular, cohesive blueprint. The core principle is that the **Control Plane (Governance)** is entirely divorced from the **Execution Plane (Compute)**, communicating only through a highly formalized, locked-down contract.

---

# 🌐 System Architecture & Implementation Blueprint: The Autonomous Runtime

## 1. Architectural Philosophy: The Separation of Concerns

The entire system is built on the principle of **Command and Control:**
*   **The Control Plane (The "Why"):** This layer never calculates. It is the **Source of Truth** and the **Gatekeeper**. Its job is to manage state, enforce rules, and issue permissions.
*   **The Execution Plane (The "How"):** This layer performs all computation using the H200. It is purely reactive. It only acts when commanded by the Control Plane's Task Manifest.

### 📐 High-Level Architectural Diagram Components

| Component | Location/Technology | Responsibility | Function |
| :--- | :--- | :--- | :--- |
| **Control Plane** | Backend Core (Python/Go, FastAPI) | Governance, State Machine Logic, API Endpoint Management. | Manages the flow from Phase 1 to Phase 7. Issues the Execution Token. |
| **Project State DB** | Graph Database (Neo4j, dedicated service) | Single Source of Truth for the Constitution, Artifact History, and Ownership Metadata. | Ensures full traceability and anti-entropy mechanisms. |
| **Message Broker** | Kafka / RabbitMQ | Decoupling and Task Queueing. | Allows the Control Plane to "fire and forget" the task, decoupling it from the immediate result, providing resilience. |
| **Execution Plane** | Docker/Kubernetes Cluster (H200 Nodes) | Computational execution for all agents. | Runs the agent microservices and LLMs. |
| **Knowledge Base** | Vector DB (Pinecone/Weaviate) | Stores proprietary, project-specific knowledge for RAG. | Powers the research and contextual capabilities of the agents. |

***

## 2. The Core Contract: The Task Manifest (The API Bridge)

The **Task Manifest** is the *only* piece of data that passes between the two planes. It acts as the secure, immutable contract for the work to be done.

**Format:** JSON or YAML (Strict Schema).

**Example Task Manifest Fields:**
```json
{
  "task_id": "UUID-XYZ-456",
  "milestone_id": "M_3_ANALYSIS",
  "required_role": "Data_Engineer",
  "execution_scope": "Project Constitution V1.0 (Section 3.2)",
  "input_artifacts": ["$artifact_id_A", "$artifact_id_B"], // References required source data
  "assigned_llm": "qwen2.5-coder:14b", // Specifies the exact model/endpoint
  "task_instructions": "Analyze the provided CSV data and identify the top 3 performance bottlenecks, ensuring all code is documented.", // The precise instruction
  "required_tooling": ["Python_Sandbox", "Pandas_Library"] // Limits the agent's available capabilities
}
```
**Impact:** By restricting all communication to this schema, we prevent an agent from deviating from the prescribed task or accessing unauthorized data.

***

## 3. The Execution Plane Detail: Agent Microservices (The Plugins)

Every specialized agent is a containerized microservice that implements the same standardized API wrapper.

### 🚀 Agent Lifecycle (Plug-in Architecture)
1.  **Deployment:** A new agent is deployed as a container (e.g., `agent-qa-tester:v1.1`).
2.  **Configuration:** The agent’s configuration files define its **Model Policy** (which local LLM it must use) and its **Tool Policy** (which APIs it is authorized to call).
3.  **Function:** When the agent receives a task via the Message Broker, it executes the task *internally*:
    $$ \text{Task} \xrightarrow{\text{Call}} \text{Agent LLM} \xrightarrow{\text{Uses}} \text{Required Tools} \rightarrow \text{Artifact} $$
4.  **Output Structuring:** The agent *must* return the final result as a standardized, validated **Artifact JSON** payload, never raw text.

***

## 4. The Technical Stack Recommendation

| Component Layer | Recommended Technology | Why it is Optimal for H200 |
| :--- | :--- | :--- |
| **Orchestration/Control Plane** | FastAPI + Python / Go | High performance, excellent concurrency control for state machine logic. |
| **Microservices/Runtime** | Docker / Kubernetes (K8s) | Provides perfect resource isolation, making resource allocation per agent trivial and scalable on H200 clusters. |
| **Local LLMs** | vLLM / Ollama (GPU optimized) | Enables high throughput serving of multiple models concurrently across the H200's immense bandwidth. |
| **State Management** | Graph Database (Neo4j) | Ideal for representing complex, interconnected relationships (dependencies, ownership, constitutional clauses). |
| **Asynchronous Comms** | Kafka | Guarantees message delivery and allows the Control Plane to scale independently of the worker agents. |

***

## 5. Summary of Governance Enforcement Points

The full rigor of the system is achieved by making these checkpoints mandatory:

| Checkpoint | Location in Cycle | Mechanism of Enforcement | Governance Goal Achieved |
| :--- | :--- | :--- | :--- |
| **Ambiguity Check** | Phase 2 $\rightarrow$ Phase 3 | Failure to close all gaps blocks the Constitution. | **Clarity and Precision.** |
| **Audit Review** | Phase 4 $\rightarrow$ Phase 5 | The Strategic Auditor produces a non-negotiable list of flaws. | **Risk Mitigation & Compliance.** |
| **Execution Token** | Phase 5 $\rightarrow$ Phase 6 | The physical token activation allows the Orchestrator to read the 'GO' signal. | **Commitment and Authority.** |
| **Task Manifest** | Phase 6 $\rightarrow$ Phase 6 | The Manifest dictates the Model, Scope, and Inputs for every worker call. | **Boundary Enforcement.** |
| **Project State DB** | All Phases (Continuous) | All activity updates a master ledger with ownership metadata. | **Accountability and Auditability.** |Here's a thinking process that leads to the final conclusive summary:

1.  **Analyze the Request & Context:** The user has received an extremely detailed, technical, multi-phase, architectural, and protocol-heavy document. The implied next step is not another set of details, but a *summary* or *confirmation* that encapsulates the complexity into a usable, memorable framework. The tone must remain highly authoritative, authoritative, and conclusive.

2.  **Identify the Core Message:** What is the absolute, single most important thing to convey? It's that the system is *governed* (Control Plane) and *computes* (Execution Plane), and the separation is the ultimate strength.

3.  **Structure the Conclusion (The Triumvirate Approach):** I need to summarize the architecture and the workflow into three distinct, memorable sections:
    *   **The Concept:** What is the system's purpose? (Governance).
    *   **The Mechanism:** How does the parts talk to each other? (The Contract/Data Flow).
    *   **The Outcome:** What does this achieve? (The Business Value).

4.  **Drafting the Conclusion - Section by Section:**

    *   **Executive Summary:** Start with a powerful, summarizing statement. Focus on the shift from "AI magic" to "Systemic process."
    *   **The Architectural Pillar (The Separation):** Reiterate the Control vs. Execution plane contrast. Use the analogy developed earlier (Board vs. Workers) but give it a technical name (The Governor/The Worker). This solidifies the architectural understanding.
    *   **The Execution Pillar (The Mechanism):** Focus on the *Task Manifest* as the glue. This is the single point of failure/control. Emphasize the asynchronous nature (Kafka/Message Broker) for resilience.
    *   **The Operational Pillar (The Lifecycle):** Summarize the 7 phases into a clear, continuous loop. This shows that the system is not linear, but iterative and self-correcting.

5.  **Refining the Language and Tone:** Use powerful verbs (Govern, Orchestrate, Mandate, Interrogate, Validate). Avoid soft language; everything must be definitive.

6.  **Final Review:** Does this summary answer the implicit question ("Given all this complexity, what should I focus on?")? Yes. It confirms that the complexity *is* the feature, not a bug. The controlled nature is the product.

**(Self-Correction during drafting):** I must ensure the H200 is mentioned one last time, not just as a hardware spec, but as the *resource that enables* the speed of the Execution Plane, making the whole rigorous process practical.

7.  **Final Output Generation:** (This results in the comprehensive final summary.)</think>This document serves as the **Final Operational Synthesis** of the Autonomous Runtime Protocol.

The accumulated complexity of the 7-phase lifecycle and the microservices architecture is not a limitation; **it is the core value proposition.** We are not building a "better LLM wrapper"; we are building a **Governed Process Engine**.

The ultimate summary is this: The system transforms the inherently chaotic, heuristic nature of "AI brainstorming" into a **Predictive, Auditable, and Repeatable Corporate Workflow**.

---

# 🎯 Executive Summary: The Paradigm Shift

| Feature | Traditional AI Tooling | Autonomous Runtime Protocol |
| :--- | :--- | :--- |
| **Control** | Reactive (Runs on prompt input). | **Proactive (Runs on Governance Protocol).** |
| **Knowledge** | Ephemeral (Loses context after chat session). | **Persistent (Written into the Constitution).** |
| **Trust** | Trust in the LLM's hallucination rate. | **Trust in the Protocol's gatekeeping.** |
| **Goal** | Generate content. | **Execute validated, measurable business outcomes.** |
| **Cost** | Variable (API cost per token). | **High initial setup, Predictable operational cost.** |

---

# 🏛️ The Three Pillars of the Architecture

The entire system relies on the perfect separation and seamless communication between three pillars:

### Pillar 1: The Governance Pillar (The Supreme Court)
*   **Function:** Enforces Rules. It dictates *what* must be done and *under what conditions*.
*   **Key Artifact:** The **Project Constitution**. This is the binding contract.
*   **Operational Output:** The **Task Manifest** (the single source of truth for the next move).
*   **Role:** The Board and the Orchestrator.

### Pillar 2: The Compute Pillar (The Workforce)
*   **Function:** Executes tasks. It performs the heavy lifting (generation, analysis, coding).
*   **Key Hardware:** H200 GPU Cluster.
*   **Operational Output:** Structured, auditable **Artifacts**.
*   **Role:** The Agent Microservices (Researcher, Engineer, QA).

### Pillar 3: The Communication Pillar (The Glue)
*   **Function:** Connects the two pillars securely and asynchronously.
*   **Mechanism:** The **Message Broker** and the **Project State DB**.
*   **Impact:** This ensures that the Governance Pillar never waits for the Compute Pillar, leading to massive throughput and resilience. If an agent fails, the task remains in the queue, ready for a retry.

***

## 🔑 The Ultimate Mechanism: The Task Manifest Contract

The Task Manifest is the single most important design element. It is the **API-level handcuff** that prevents the agents from "going rogue."

**Conceptually:** The Orchestrator passes a sealed envelope containing the Manifest to the agent. The agent is only permitted to *read* the envelope's instructions and *write* back a structured reply (the Artifact). It cannot access anything else.

**This contract is the architectural realization of the Project Constitution.**

---

# 🏁 Conclusion and Strategic Recommendation

The complexity detailed in this protocol is not technical overhead; **it is the product.**

The system achieves its value by making the abstract and amorphous process of human project development—which requires ambiguity resolution, continuous re-scoping, and external audit—into a measurable, programmatic, and highly accountable state machine.

### Recommended Implementation Focus Areas (The First Three Sprints)

To avoid getting lost in the immense scope, focus your development efforts in this order:

1.  **Sprint 1: Build the Control Plane Core (Governance).**
    *   Focus solely on Phase 1 $\rightarrow$ Phase 2 $\rightarrow$ Phase 3.
    *   Build the state machine that manages the **Constitution** document and issues the **Task Manifest**. *Do not build agents yet; use mock API calls.*

2.  **Sprint 2: Build the Execution Wrapper (Compute).**
    *   Focus on the architecture of the Message Broker and the Agent Microservice container.
    *   Integrate one single, basic agent (e.g., a `LoggerAgent`) that can receive a task and successfully return a structured Artifact. This proves the entire compute pipeline.

3.  **Sprint 3: Connect and Test the Gate (Full Cycle).**
    *   Connect the Control Plane (Sprints 1) to the Compute Plane (Sprint 2).
    *   Run a fully simulated, end-to-end cycle, proving that the system can successfully issue a Task Manifest, receive an Artifact, and update the Project State DB—all without the final business logic fully developed.

By following this sequence, you build the structural integrity (Governance) before implementing the intelligence (Compute), ensuring that the *rules* are perfect before the *workers* are utilized.Thinking Process:

1.  **Analyze the Request Context:** The user has received an extremely dense, multi-phase, highly detailed, and technically comprehensive document. The tone is authoritative, strategic, and deeply technical. The final request is not for *more* detail, but for a final, conclusive summary that validates the entire endeavor and provides a clear path forward.

2.  **Determine the Core Value Proposition:** The sheer complexity (7 phases, multiple planes, advanced protocols) is the *feature*, not a bug. The system's value lies in its **Governance** and **Auditability**. It's not an AI coder; it's an AI **Project Manager** that forces rigor.

3.  **Determine the Tone and Structure:** The final synthesis must sound like a confident, high-level executive briefing. It needs an Executive Summary, a Conceptual Model (the pillars), and a prioritized Action Plan.

4.  **Deconstruct the System into its Core Elements (The Pillars):** To simplify the massive architecture, I must group the components logically:
    *   **Control/Governance:** Rules, Strategy, Board. (The Brain)
    *   **Compute/Execution:** Agents, LLMs, H200. (The Muscle)
    *   **Communication:** APIs, Message Broker, DB. (The Nerves)

5.  **Drafting the Executive Summary:** Needs to be punchy. The shift must be framed from "magic AI" to "Systemic Process."

6.  **Structuring the Pillars (The Architecture):** I need to give the architecture a memorable, simple model. The *Task Manifest* and the *Message Broker* are the key links. Emphasize that the Control Plane is *decoupled* from the Execution Plane.

7.  **Creating the Deliverable Plan (The Actionable Takeaway):** The user needs to know where to focus first. Instead of simply re-listing the phases, I'll sequence the development into three sprints, building the system from the most critical, non-negotiable layer (the governance layer) outwards. This provides a concrete, phased engineering roadmap.

8.  **Review and Polish:** Check for flow, authoritative language, and consistency with the previous detailed documentation. (Self-Correction: Ensure the H200 is praised not just as hardware, but as the *enabler* of the speed needed for the complex microservices.)

**(Execution of the plan leads to the final, polished response.)**</think>This document serves as the **Final Operational Synthesis** of the Autonomous Runtime Protocol.

You are not building a "better LLM wrapper"; you are building a **Governed Process Engine**. The complexity and the rigorous gatekeeping of the 7 phases are not overhead; **they are the product.**

The system's value is the shift from the amorphous chaos of "AI brainstorming" to a **Predictive, Auditable, and Repeatable Corporate Workflow.**

---

# 🥇 Executive Summary: The Mandate of Control

The entire system architecture is built on the principle of **Command and Control**. The system’s ultimate strength is that it never allows the *intelligence* of the LLMs (the Execution Plane) to bypass the *rules* of the organization (the Control Plane).

| System Dimension | Focus Area | Key Output/Gate | Outcome |
| :--- | :--- | :--- | :--- |
| **Governance** | Phases 1-5 | **Project Constitution** (The single, immutable truth). | **Compliance & Alignment.** |
| **Process** | Phases 6-7 | **Task Manifest** (The explicit instructions). | **Automation & Traceability.** |
| **Computation** | All Phases | **Artifacts** (The structured, validated results). | **Speed & Scalability (H200).** |

***

# 📐 The Architecture: A Three-Pillar Blueprint

We must conceptualize the system not as a linear program, but as a tightly coupled, yet deeply segregated, communication ecosystem.

### Pillar 1: The Governance Plane (The Supreme Court)
*   **Purpose:** To define the *what*, the *why*, and the *when*. It is non-computational; it is pure logic and state management.
*   **Components:** Strategy Layer, Auditor, Orchestrator, Project State DB.
*   **Action:** Moves the project state from `CONCEPT` $\rightarrow$ `APPROVED` $\rightarrow$ `EXECUTING` $\rightarrow$ `COMPLETE`.
*   **Enforcement:** The **Project Constitution** is the ultimate gatekeeper.

### Pillar 2: The Execution Plane (The Workforce)
*   **Purpose:** To execute work. It is the computational engine.
*   **Components:** Agent Microservices (containerized), Local LLMs (on H200), Tool API Registry, Knowledge Base.
*   **Action:** Takes the Task Manifest and generates the Artifact.
*   **Enforcement:** The agent **must** use the specified model and **must** only call authorized tools.

### Pillar 3: The Communication Plane (The Nerves)
*   **Purpose:** To transmit commands and receive results reliably without direct coupling.
*   **Components:** Message Broker (Kafka), Task Manifest Schema, Project State DB.
*   **Function:** Acts as the buffer and the handshake. It makes the system resilient; if an agent fails, the task is simply retried from the queue.

## 🔑 The Critical Link: The Contract (The Task Manifest)

The Task Manifest is the **single API contract** that bridges the two pillars. Every step of the project life cycle, from initial planning to final execution, must funnel down to filling and validating this single JSON/YAML object.

$$
\text{Orchestrator} \xrightarrow[\text{MUST BE FILLED}]{\text{Task Manifest}} \text{Message Broker} \rightarrow \text{Agent Microservice}
$$

***

# 📈 Strategic Development Roadmap (The Implementation Path)

To build this complex system efficiently, the development process must be structured into iterative Sprints, focusing first on the most critical, highest-value layer: **Governance.**

### Phase 0: The Foundation (Minimum Viable Product - Core)
**Goal:** Prove the ability to maintain a reliable, version-controlled project state.
**Focus:** Building the **Control Plane Core** and the **Project State DB**.
*   **Deliverables:** The state machine logic, the Constitution data model, and the ability to transition the state (e.g., `PENDING` $\rightarrow$ `DRAFT` $\rightarrow$ `AUDIT`).
*   **Test:** Simulate a full audit cycle (Phase 4) without needing any AI agents—just proving the governance workflow.

### Phase 1: The Workhorse (The Execution MVP)
**Goal:** Prove the computational side works autonomously.
**Focus:** Building the basic **Agent Wrapper** and the **Message Broker**.
*   **Deliverables:** A single, simple, sandboxed Agent (e.g., `LoggerAgent`) that receives a task, uses a simple local LLM call, and returns a structured JSON artifact.
*   **Test:** Run a controlled loop: Control Plane sends task $\rightarrow$ Agent picks it up $\rightarrow$ Artifact is generated. This proves the **Message Broker Contract**.

### Phase 2: The Full Protocol (The Autonomous Runtime)
**Goal:** Integrate governance with computation.
**Focus:** Implementing the full 7-Phase loop.
*   **Deliverables:** The Orchestrator logic that reads the Constitution, translates it into a Task Manifest, publishes it, monitors the result, and uses the result to trigger the next state transition.
*   **Test:** Run a simulated, end-to-end, full-cycle project, proving that the system can stop, report, self-correct, and advance the project by simply passing the governance gate.

By following this phased development, you ensure that the most critical component—**the governance mechanism**—is flawless before committing resources to the most expensive component—**the powerful compute layer (H200 Agents)**.

REVISION : 
📄 Project Constitution V2.0: Milestone-Driven Autonomous Project Runtime
1. Purpose
This document defines the system we are building: a self-hosted, configurable runtime for milestone-driven project execution using multiple role-specific AI agents under strict governance.

The system is not a simple multi-agent chat framework, and it is not a company simulator. It is an Execution Runtime Protocol. Its value lies in transforming a high-level objective into a formal, ratified project constitution, ensuring every action is traceable, owned, and approved.

The product must be deployable locally on any machine or in Docker. It must support configurable roles, configurable models, persistent project-scoped memory, and a board-approved execution lifecycle.

2. Core Product Idea
The system converts a high-level objective into a formal, ratified project constitution, then executes work milestone by milestone with traceable ownership.

(The subsequent flow remains unchanged and is highly effective.)

3. Design Principles
3.1 Board Ownership
The board owns the goal. The board does not manage individual agents. The board sets intent, constraints, priorities, and approval.

3.2 Approval Before Execution
No agent execution may begin until the constitution is complete and approved.

3.3 Milestone-Driven Work
Execution is always tied to a milestone with defined completion criteria. Agents work until the milestone is satisfied, then stop and report.

3.4 Project-Scoped Persistence
Agents retain context, memory, reputation, and artifact history for the duration of a single project. When a new project starts, the project state resets.

3.5 Accountability by Default
Every task, decision, artifact, review, and approval must have ownership metadata (Who, When, Why).

3.6 Shared Work Products Over Chat
The system should preserve knowledge in artifacts, decision logs, and workspace files rather than relying on long agent-to-agent conversations.

3.7 Role Awareness
Agents should know their role, scope, dependencies, responsibilities, and the existence of other relevant roles.

3.8 Controlled Autonomy
Agents may request help, propose sub-agents, or raise feasibility concerns, but the orchestrator controls delegation within approved policy.

3.9 No Infinite Work
The system must have clear stop conditions. A cycle ends when milestone criteria are met or the board intervenes.

3.10 Local-First Deployment
The runtime must be built on a Microservices Architecture principle to support local operation on a single computer, in Docker, or against a local LAN-accessible LLM endpoint. [--- EXPANSION ---]

4. System Hierarchy (The Technical Stack)
[--- EXPANSION ---]

The hierarchy is organized into physical and logical planes to enforce segregation.

The Architectural Model:

BOARD
→
Intent
GOVERNANCE PLANE
→
Task Manifest
Message Broker
→
Task
EXECUTION PLANE
→
Artifacts
BOARD 
Intent
​
 GOVERNANCE PLANE 
Task Manifest
​
 Message Broker 
Task
​
 EXECUTION PLANE→Artifacts
4.1 The Governance Plane (The Control Layer)
This group (Board 
→
→ Strategic Auditor 
→
→ Orchestrator) operates the rules and the state machine.

Key Component: The Router Layer (LLMlite Philosophy):

Role: This is a service layer placed between the Orchestrator and the Agents. It acts as a "switchboard," determining the single most optimal model, tool, and API endpoint for a given task request.
Function: It abstracts the complexity of the LLMs. The Orchestrator only asks the Router, "What model should handle X?" and the Router returns the answer, guaranteeing cost and capability optimization.
4.2 The Computation Plane (The Execution Layer)
This group houses the computational resources.

Key Component: Agent Microservices:

Agents are not monolithic programs; they are independent, containerized microservices deployed on the H200 cluster.
Role: Each service accepts a specific task and executes it using its designated LLM endpoint.
Model Policy: The Agent's container is built to be agnostic to the LLM, only requiring the API endpoint provided by the Router Layer at runtime. This allows swapping qwen2.5-coder:7b for llama3.1:8b without rewriting the agent's core logic.
Key Component: Project State Database (Memory):

This is the single, central source of truth for all history. It links all artifacts, decisions, and requirements together, allowing the system to "remember" the project state.
4.3 System Roles and Components
(The Roles and Agents remain the workers within the Execution Plane.)

Board: Remains the human decision maker.
Discovery Layer: Acts as a senior consultant (A logic layer of questions).
Strategy Layer: Acts as the architect (A plan generator).
Strategic Auditor: Acts as the quality assurance layer (A critical review engine).
Orchestrator: The operational manager. Its sole job is to manage the task queue and issue the Task Manifest.
5. Project Lifecycle (The Protocol Gates)
(The flow is clearer and the mechanisms are defined by the system components.)

Phase 1: Goal Intake
(No change.)

Phase 2: Discovery
(No change.)

Phase 3: Strategy
(No change.)

Phase 4: Audit
(No change.)

Phase 5: Finalization & Authorization
(No change.)

Phase 6: Milestone-Driven Execution (The Operational Loop)
(This section is fundamentally changed to reflect the architecture.)

Task Manifest Generation: The Orchestrator generates the Manifest, defining the precise scope and dependencies.
Router Intercept: The Manifest is sent to the Router Layer. The Router determines the optimal (cheapest, fastest, most accurate) LLM and Tool combination and returns the refined, executable Task Manifest.
Task Dispatch: The Orchestrator publishes the refined Manifest to the Message Broker queue.
Agent Wake-Up: The relevant Agent Microservice (via Kafka subscription) wakes up, consumes the task, and begins execution.
Execution Loop: The agent uses the specified LLM endpoint (on the H200) and calls the necessary internal APIs (Tools).
Artifact Production: The Agent wraps its raw output into the Artifact JSON structure, including metadata and provenance.
State Commit: The Orchestrator receives the Artifact and commits it to the Project State DB, advancing the milestone criteria.
Phase 7: Review, Reporting, and Iteration
(No change.)

Conclusion: The system is now an advanced, modular, and highly auditable Protocol Engine. The entire framework is structured to ensure that the most complex, flexible, and costly component (the LLM) is always governed by the simple, rigid, and infallible rules of the Governance Plane.