[SKILL: Python FastAPI]

Best Practices:
1. Always use Pydantic models for request and response validation.
2. Group routes into `APIRouter` instances to keep `main.py` clean.
3. Use Dependency Injection (`Depends()`) for database sessions and authentication.
4. Return specific HTTP exceptions (`raise HTTPException(status_code=404, detail="Item not found")`) instead of generic 500 errors.
5. Use asynchronous endpoint definitions (`async def`) ONLY when calling asynchronous code or making non-blocking I/O. If running blocking code, use standard `def`.

Common Snippets:

# Dependency Example
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Router Example
from fastapi import APIRouter, Depends
router = APIRouter()

@router.get("/items/{item_id}")
def get_item(item_id: int, db: Session = Depends(get_db)):
    pass
