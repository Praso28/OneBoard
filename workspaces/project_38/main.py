import sqlite3
from sqlalchemy import create_engine, Column, Integer, String, Boolean, Date
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from fastapi import FastAPI, Depends, HTTPException, status, Query
from pydantic import BaseModel
from typing import List, Optional
import datetime

# Define the database path
DATABASE_URL = 'sqlite:///tasks.db'

# 1. Setup SQLAlchemy Base
Base = declarative_base()

# 2. Define the ORM Model
class Task(Base):
    __tablename__ = 'tasks'

    # ID: Primary key, auto-incrementing integer
    id = Column(Integer, primary_key=True)
    # Title: Text field for the task name
    title = Column(String, nullable=False)
    # Completed: Boolean field (SQLite stores this as 0 or 1)
    completed = Column(Boolean, default=False)
    # Priority: String field (e.g., 'High', 'Medium', 'Low')
    priority = Column(String, default='Medium')
    # Start Date: Date field
    start_date = Column(Date, nullable=True)
    # Due Date: Date field (renaming 'end_date' conceptually)
    due_date = Column(Date, nullable=True)

    def __repr__(self):
        return f"Task(id={self.id}, title='{self.title}', completed={self.completed}, priority='{self.priority}', start_date={self.start_date}, due_date={self.due_date})"

# --- FastAPI Dependency Setup ---

def get_db():
    """Provides a database session dependency."""
    # Create the SQLAlchemy Engine
    engine = create_engine(DATABASE_URL, connect_args={'check_same_thread': False})
    # Create tables defined in Base (Task model) if they don't exist
    Base.metadata.create_all(engine)
    # Create a configured SessionLocal class
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    try:
        yield db
    finally:
        # Ensure the session is closed regardless of success or failure
        db.close()

# --- Pydantic Schemas for Request/Response Validation ---
class TaskCreate(BaseModel):
    title: str
    completed: bool = False
    priority: str = 'Medium'
    start_date: Optional[datetime.date] = None
    due_date: Optional[datetime.date] = None

class TaskResponse(BaseModel):
    id: int
    title: str
    completed: bool
    priority: str
    start_date: Optional[datetime.date]
    due_date: Optional[datetime.date]

    class Config:
        # Maps database object attributes to the model fields
        orm_mode = True

class TaskUpdate(BaseModel):
    completed: bool

# --- FastAPI Initialization ---
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="OneBoard Task Manager")

# Configure CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 3. Database/Startup Setup (optional, but good practice to run setup once)
@app.on_event("startup")
async def startup_event():
    # Note: The get_db dependency handles table creation on first use,
    # but we can confirm connection here.
    print("Database connection initialized and tables checked.")

# --- API Endpoints ---
@app.get("/tasks", response_model=List[TaskResponse])
def read_tasks(
    db: SessionLocal = Depends(get_db),
    priority: Optional[str] = Query(None, description="Filter by task priority (High, Medium, Low)"),
    start_date: Optional[datetime.date] = Query(None, description="Filter tasks starting on or after this date (YYYY-MM-DD)"),
    end_date: Optional[datetime.date] = Query(None, description="Filter tasks due by this date (YYYY-MM-DD)"),
    sort_by: Optional[str] = Query(None, description="Field to sort results by (e.g., id, title, due_date)"),
    sort_order: Optional[str] = Query('asc', description="Sort order (asc or desc)")
): 
    """Retrieves tasks with optional filtering and sorting."""
    query = db.query(Task)
    
    # 1. Filtering by Priority
    if priority is not None:
        query = query.filter(Task.priority == priority.capitalize())
        
    # 2. Filtering by Start Date
    if start_date is not None:
        # We use >= to get tasks on or after the start_date
        query = query.filter(Task.start_date >= start_date)

    # 3. Filtering by Due Date (End Date)
    if end_date is not None:
        # We use <= to get tasks due on or before the end_date
        query = query.filter(Task.due_date <= end_date)

    # 4. Sorting Logic
    # Map incoming sort_by string to a valid column name on the Task model
    sort_map = { 
        'id': Task.id, 
        'title': Task.title, 
        'due_date': Task.due_date, 
        'start_date': Task.start_date
    }

    if sort_by and sort_by.lower() in sort_map:
        sort_column = sort_map[sort_by.lower()]
        
        # Validate sort order and apply ordering
        if sort_order.lower() == 'desc':
            query = query.order_by(sort_column.desc())
        else:
            query = query.order_by(sort_column.asc())
    # Else: default sort (usually by primary key or insertion order)

    try:
        tasks = query.all()
        return tasks
    except Exception as e:
        print(f"Error reading tasks: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Could not retrieve tasks due to a database error.")

@app.post("/tasks", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
def create_task(task_data: TaskCreate, db: SessionLocal = Depends(get_db)): 
    """Creates and adds a new task to the database, accepting detailed parameters."""
    try:
        # 1. Create the ORM model instance, passing all required parameters
        new_task = Task(
            title=task_data.title,
            completed=task_data.completed,
            priority=task_data.priority,
            start_date=task_data.start_date,
            due_date=task_data.due_date
        )
        
        # 2. Add and commit
        db.add(new_task)
        db.commit()
        # 3. Refresh to get the auto-generated ID
        db.refresh(new_task)
        
        return new_task
    except Exception as e:
        print(f"Error creating task: {e}")
        # Rollback in case of failure
        db.rollback()
        # Standardized error response for API consumers
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Internal server error: {str(e)}")

@app.put("/tasks/{task_id}", response_model=TaskResponse)
def update_task(task_id: int, task_data: TaskUpdate, db: SessionLocal = Depends(get_db)):
    """Updates task completion status in the database."""
    try:
        db_task = db.query(Task).filter(Task.id == task_id).first()
        if not db_task:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
        
        db_task.completed = task_data.completed
        db.commit()
        db.refresh(db_task)
        return db_task
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error updating task: {e}")
        db.rollback()
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Internal server error: {str(e)}")

# 5. Main function entry point (for local testing/demonstration)
def main():
    import uvicorn
    print("Starting FastAPI server on http://127.0.0.1:8000")
    uvicorn.run(app, host="127.0.0.1", port=8000)

if __name__ == "__main__":
    main()