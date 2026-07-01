import os
import subprocess
import shutil
import time
import logging

logger = logging.getLogger("workspace_manager")

class WorkspaceManager:
    def __init__(self, base_dir: str):
        self.base_dir = base_dir
        os.makedirs(self.base_dir, exist_ok=True)
        
    def get_workspace_path(self, project_id: int) -> str:
        return os.path.join(self.base_dir, f"project_{project_id}")

    def prepare_agent_workspace(self, project_id: int) -> str:
        """Initialize the shared bare/base workspace for the project if it doesn't exist."""
        import time
        path = self.get_workspace_path(project_id)
        os.makedirs(path, exist_ok=True)
        
        lock_file = os.path.join(path, ".init.lock")
        
        # Simple file-based lock with timeout
        if not os.path.exists(os.path.join(path, ".git")):
            try:
                # Try to create the lock file exclusively
                fd = os.open(lock_file, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
                os.close(fd)
                
                try:
                    # We have the lock, initialize the repo
                    print(f"Initializing fresh git repo for project {project_id}...")
                    subprocess.run(["git", "init"], cwd=path, check=True, capture_output=True)
                    
                    # Configure local git user
                    subprocess.run(["git", "config", "user.name", "OneBoard Orchestrator"], cwd=path, check=True, capture_output=True)
                    subprocess.run(["git", "config", "user.email", "orchestrator@oneboard.local"], cwd=path, check=True, capture_output=True)

                    # Create .gitignore to prevent committing generated runtime artifacts
                    gitignore_path = os.path.join(path, ".gitignore")
                    with open(gitignore_path, "w") as f:
                        f.write("\n".join([
                            "# Python",
                            "__pycache__/",
                            "*.py[cod]",
                            ".venv/",
                            "venv/",
                            "*.egg-info/",
                            "dist/",
                            "build/",
                            "",
                            "# Node",
                            "node_modules/",
                            "dist/",
                            ".next/",
                            "*.log",
                            "",
                            "# OS / Editor",
                            ".DS_Store",
                            "Thumbs.db",
                            ".env",
                            ".env.local",
                            "*.env",
                            "",
                            "# OneBoard runtime",
                            "exports/",
                            "*.db",
                            "*.sqlite",
                        ]))
                    
                    # Create an initial commit so we have a main branch
                    readme_path = os.path.join(path, "README.md")
                    with open(readme_path, "w") as f:
                        f.write(f"# Project {project_id}\n\nInitialized by OneBoard.")
                    
                    subprocess.run(["git", "checkout", "-b", "main"], cwd=path, capture_output=True)
                    subprocess.run(["git", "add", "."], cwd=path, check=True, capture_output=True)
                    subprocess.run(["git", "commit", "-m", "Initial commit"], cwd=path, check=True, capture_output=True)
                finally:
                    # Always release the lock
                    if os.path.exists(lock_file):
                        os.remove(lock_file)
            except OSError:
                # Someone else has the lock, wait for them to finish
                print(f"Waiting for project {project_id} initialization lock...")
                attempts = 0
                while not os.path.exists(os.path.join(path, ".git")) and attempts < 20:
                    time.sleep(0.5)
                    attempts += 1
                
            except subprocess.CalledProcessError as e:
                print(f"Error initializing git repo in {path}: {e.stderr}")
                if os.path.exists(lock_file):
                    os.remove(lock_file)
        
        return path

    def initialize_workspace(self, project_id: int) -> str:
        """Create the workspace directory and initialize a git repo."""
        return self.prepare_agent_workspace(project_id)

    def get_agent_workspace(self, project_id: int, role: str) -> str:
        """Get or create an isolated Git worktree for an agent role."""
        path = self.get_workspace_path(project_id)
        if not os.path.exists(os.path.join(path, ".git")):
            self.initialize_workspace(project_id)
            
        role_slug = role.lower().replace(" ", "_")
        agent_dir = os.path.join(path, "agent", role_slug)
        branch_name = f"agent_{role_slug}"
        
        if not os.path.exists(agent_dir):
            os.makedirs(os.path.dirname(agent_dir), exist_ok=True)
            try:
                # Check if branch exists
                status = subprocess.run(["git", "branch", "--list", branch_name], cwd=path, capture_output=True, text=True)
                if branch_name not in status.stdout:
                    subprocess.run(["git", "branch", branch_name, "main"], cwd=path)
                
                # Create worktree
                subprocess.run(["git", "worktree", "add", agent_dir, branch_name], cwd=path, check=True)
            except subprocess.CalledProcessError as e:
                # Fallback to main branch if worktree fails
                print(f"Failed to create worktree: {e}")
                return path
        return agent_dir

    def merge_agent_branches(self, project_id: int):
        """Merge all agent branches back into main and clean up worktrees."""
        path = self.get_workspace_path(project_id)
        if not os.path.exists(os.path.join(path, "agent")):
            return
            
        # Ensure we are on main
        subprocess.run(["git", "checkout", "main"], cwd=path, check=True, capture_output=True)
        
        for role_slug in os.listdir(os.path.join(path, "agent")):
            agent_dir = os.path.join(path, "agent", role_slug)
            branch_name = f"agent_{role_slug}"
            
            if os.path.isdir(agent_dir):
                # Add/commit any lingering changes in the worktree
                subprocess.run(["git", "add", "."], cwd=agent_dir, capture_output=True)
                subprocess.run(["git", "commit", "-m", f"Final auto-commit for {role_slug}", "--allow-empty"], cwd=agent_dir, capture_output=True)
                
                # Merge into main
                try:
                    subprocess.run(["git", "merge", branch_name, "--no-edit"], cwd=path, check=True, capture_output=True)
                except subprocess.CalledProcessError as e:
                    logger.error(f"Merge conflict for {branch_name}", extra={"project_id": project_id})
                    subprocess.run(["git", "merge", "--abort"], cwd=path, capture_output=True)
                
                # Remove worktree and branch
                subprocess.run(["git", "worktree", "remove", "-f", agent_dir], cwd=path, capture_output=True)
                subprocess.run(["git", "branch", "-D", branch_name], cwd=path, capture_output=True)

    def commit_changes(self, project_id: int, agent_role: str, agent_id: str, message: str) -> bool:
        """Stage all changes and commit them on behalf of an agent in their worktree."""
        # Use the agent's specific worktree if it exists
        path = self.get_agent_workspace(project_id, agent_role)
        if not os.path.exists(os.path.join(path, ".git")):
            self.initialize_workspace(project_id)

        try:
            # Add all changes
            subprocess.run(["git", "add", "."], cwd=path, check=True, capture_output=True)
            
            # Check if there are changes to commit
            status = subprocess.run(["git", "status", "--porcelain"], cwd=path, check=True, capture_output=True, text=True)
            if not status.stdout.strip():
                print(f"[WorkspaceManager] No changes to commit for project {project_id}")
                return False
                
            # Commit
            commit_msg = f"[{agent_role} {agent_id}] {message}"
            
            # Temporarily configure the local author
            author = f"{agent_role}_{agent_id} <{agent_id}@agent.oneboard.local>"
            subprocess.run(
                ["git", "commit", "--author", author, "-m", commit_msg],
                cwd=path, check=True, capture_output=True, text=True
            )
            print(f"[WorkspaceManager] Committed changes for project {project_id} by {agent_role}")
            return True
        except subprocess.CalledProcessError as e:
            print(f"Error committing changes in {path}: {e.stderr}")
            return False

    def clear_workspace(self, project_id: int):
        """DANGER: completely remove a project workspace."""
        path = self.get_workspace_path(project_id)
        if os.path.exists(path):
            shutil.rmtree(path)
