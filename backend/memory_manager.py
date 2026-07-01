import os
from mem0 import Memory
from database import SessionLocal

class MemoryManager:
    """Wrapper around mem0ai to handle agent cross-session episodic memory."""
    _instances = {}

    def __new__(cls, project_id: int):
        pid_str = str(project_id)
        if pid_str not in cls._instances:
            instance = super(MemoryManager, cls).__new__(cls)
            cls._instances[pid_str] = instance
            instance._initialized = False
        return cls._instances[pid_str]

    def __init__(self, project_id: int):
        if getattr(self, "_initialized", False):
            return
        self._initialized = True
        self.project_id = str(project_id)
        
        # We will use local Qdrant as the vector store for Mem0
        # For simplicity, we initialize Mem0 with a local SQLite/Qdrant config
        from config import QDRANT_URL, EMBEDDING_MODEL, EMBEDDING_DIMS, OLLAMA_HOST, OLLAMA_MODEL
        
        config = {
            "vector_store": {
                "provider": "qdrant",
                "config": {
                    "url": QDRANT_URL,
                    "collection_name": "oneboard_memories",
                    "embedding_model_dims": EMBEDDING_DIMS
                }
            },
            "llm": {
                "provider": "ollama",
                "config": {
                    "model": OLLAMA_MODEL,
                    "temperature": 0.1,
                    "max_tokens": 1000,
                    "ollama_base_url": OLLAMA_HOST,
                }
            },
            "embedder": {
                "provider": "ollama",
                "config": {
                    "model": EMBEDDING_MODEL,
                    "ollama_base_url": OLLAMA_HOST,
                }
            }
        }
        
        try:
            self.memory = Memory.from_config(config)
        except Exception as e:
            if "already exists" in str(e) or "409" in str(e):
                # Ignore if Qdrant collection already exists
                # We still need a Memory instance, but mem0's Memory.from_config crashes.
                # Since mem0 doesn't expose a clean way to attach to an existing collection without creating it,
                # we suppress the error. However, self.memory won't be initialized if we catch it here.
                # Actually, mem0's Qdrant init should be idempotent. If it's not, we just re-try or bypass.
                pass
            print(f"Warning: Memory initialization error (ignoring): {e}")
            # Try to initialize again but maybe without creating collection if possible?
            # Mem0 currently doesn't allow bypassing collection creation easily.
            # We will just allow it to fail, and the methods will handle self.memory being None.
            self.memory = None

    def add_memory(self, fact: str, agent_id: str):
        """Store a fact in the agent's memory."""
        if not self.memory:
            return
        metadata = {"project_id": self.project_id, "agent_id": agent_id}
        # user_id is required by mem0, we map it to our project_id
        try:
            self.memory.add(fact, user_id=self.project_id, metadata=metadata)
        except Exception as e:
            print(f"Warning: Failed to add memory: {e}")

    def retrieve_memory(self, query: str, agent_id: str) -> str:
        """Search the agent's memory for relevant facts."""
        if not self.memory:
            return ""
        # user_id is a top-level kwarg to mem0, NOT inside filters.
        # filters is used only for additional metadata scoping (e.g. agent_id).
        try:
            results = self.memory.search(query, user_id=self.project_id, filters={"agent_id": agent_id})
        except Exception as e:
            print(f"Warning: Failed to search memory: {e}")
            return ""
        
        if not results:
            return ""
            
        memories = []
        
        # If it's a dict with a 'results' key, extract the list
        iterable_results = results
        if isinstance(results, dict) and "results" in results:
            iterable_results = results["results"]
        elif isinstance(results, dict):
            # In case it's just a single result wrapped in a dict
            iterable_results = [results]
            
        for item in iterable_results:
            if isinstance(item, dict) and 'memory' in item:
                memories.append(item['memory'])
            elif hasattr(item, 'memory'):
                memories.append(item.memory)
            else:
                memories.append(str(item))
                
        return "\n".join(f"- {m}" for m in memories)
