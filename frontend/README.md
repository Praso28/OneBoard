# OneBoard Frontend

A premium React dashboard to manage autonomous agent workflows.

## Key Updates
1. **Dynamic Event Feed:** The Agent Feed now fetches historical events and streams live updates via WebSockets backed by NATS.
2. **Strict Phase Transitions:** The UI correctly hides execution interfaces during the Discovery phase, displaying only the interactive Discovery Chat.
3. **Artifact & Strategy Support:** Added `ConstitutionView`, `ArtifactBrowser`, and `MilestonePanel` to visualize the outputs of the new Strategy and Auditor agents.
4. **Decoupled Configuration:** Centralized API endpoints and added UI support for pulling and managing SOTA local models like DeepSeek.

## Running

```bash
npm install
npm start
```
