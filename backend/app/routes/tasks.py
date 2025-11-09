"""
API routes for task management.
"""
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models import Task, Meeting, User
from app.schemas import TaskResponse, TaskUpdate

router = APIRouter(prefix="/api/tasks", tags=["tasks"])

DEMO_USER_ID = 1


def get_demo_user(db: Session) -> User:
    """Get or create demo user."""
    user = db.query(User).filter(User.id == DEMO_USER_ID).first()
    if not user:
        user = User(
            id=DEMO_USER_ID,
            email="demo@example.com",
            name="Demo User"
        )
        db.add(user)
        db.commit()
        db.refresh(user)
    return user


@router.patch("/{task_id}", response_model=TaskResponse)
def update_task(
    task_id: int,
    task_update: TaskUpdate,
    db: Session = Depends(get_db)
):
    """Update a task (text, owner, due_date, status)."""
    user = get_demo_user(db)
    
    task = db.query(Task).join(Meeting).filter(
        Task.id == task_id,
        Meeting.user_id == user.id
    ).first()
    
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    # Update fields
    if task_update.text is not None:
        task.text = task_update.text
    if task_update.owner is not None:
        task.owner = task_update.owner
    if task_update.due_date is not None:
        task.due_date = task_update.due_date
    if task_update.status is not None:
        if task_update.status not in ["open", "done"]:
            raise HTTPException(status_code=400, detail="Status must be 'open' or 'done'")
        task.status = task_update.status
    
    task.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(task)
    
    return task

