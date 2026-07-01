import os
import glob
from sqlalchemy.orm import Session
from database import SessionLocal
import models
import ollama

from config import EMBEDDING_MODEL, OLLAMA_HOST

def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> list[str]:
    """Split text into chunks with overlap for better context retention."""
    lines = text.splitlines()
    chunks = []
    current_chunk = []
    current_size = 0
    
    for line in lines:
        line_len = len(line)
        if current_size + line_len > chunk_size and current_chunk:
            chunks.append("\n".join(current_chunk))
            # Keep the last few lines for overlap
            current_chunk = current_chunk[-max(1, overlap // 50):]
            current_size = sum(len(l) for l in current_chunk)
            
        current_chunk.append(line)
        current_size += line_len
        
    if current_chunk:
        chunks.append("\n".join(current_chunk))
        
    return chunks

def ingest_workspace(project_id: int, workspace_dir: str):
    """Read all source files, chunk them, embed them, and store in PostgreSQL."""
    db: Session = SessionLocal()
    try:
        # Clear existing chunks for this project to prevent duplicates during testing
        db.query(models.CodeChunk).filter(models.CodeChunk.project_id == project_id).delete()
        db.commit()
        
        # Read all python files for simplicity (in prod, we'd read JS, TS, etc.)
        search_pattern = os.path.join(workspace_dir, "**", "*.py")
        files = glob.glob(search_pattern, recursive=True)
        
        for file_path in files:
            # Skip virtual environments or .git
            if "venv" in file_path or ".git" in file_path:
                continue
                
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()
            except Exception as e:
                print(f"Failed to read {file_path}: {e}")
                continue
                
            chunks = chunk_text(content)
            for idx, chunk in enumerate(chunks):
                # Generate embedding
                import json
                try:
                    client = ollama.Client(host=OLLAMA_HOST)
                    response = client.embeddings(model=EMBEDDING_MODEL, prompt=chunk)
                    embedding = response["embedding"]
                    
                    db_chunk = models.CodeChunk(
                        project_id=project_id,
                        file_path=file_path,
                        chunk_index=idx,
                        content=chunk,
                        embedding=json.dumps(embedding)
                    )
                    db.add(db_chunk)
                except Exception as e:
                    print(f"Failed to embed chunk {idx} of {file_path}: {e}")
                    
        db.commit()
        print(f"Successfully ingested workspace for project {project_id}")
    finally:
        db.close()

def retrieve_relevant_code(project_id: int, query: str, top_k: int = 3) -> list[models.CodeChunk]:
    """Retrieve the most relevant code chunks using semantic vector search."""
    db: Session = SessionLocal()
    try:
        client = ollama.Client(host=OLLAMA_HOST)
        response = client.embeddings(model=EMBEDDING_MODEL, prompt=query)
        query_embedding = response["embedding"]
        
        import json
        import math
        
        def cosine_similarity(v1, v2):
            dot_product = sum(a*b for a, b in zip(v1, v2))
            mag1 = math.sqrt(sum(a*a for a in v1))
            mag2 = math.sqrt(sum(b*b for b in v2))
            if mag1 == 0 or mag2 == 0: return 0
            return dot_product / (mag1 * mag2)
            
        all_chunks = db.query(models.CodeChunk).filter(models.CodeChunk.project_id == project_id).all()
        scored_chunks = []
        for c in all_chunks:
            if c.embedding:
                try:
                    c_emb = json.loads(c.embedding)
                    sim = cosine_similarity(query_embedding, c_emb)
                    scored_chunks.append((sim, c))
                except Exception:
                    pass
                    
        scored_chunks.sort(key=lambda x: x[0], reverse=True)
        return [c for _, c in scored_chunks[:top_k]]
    except Exception as e:
        print(f"Error retrieving code chunks: {e}")
        return []
    finally:
        db.close()
