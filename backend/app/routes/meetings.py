"""
API routes for meeting management.
"""
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, BackgroundTasks
from sqlalchemy.orm import Session
from sqlalchemy import desc
from typing import List, Optional
from datetime import datetime
import os

from app.database import get_db
from app.models import Meeting, AudioAsset, Transcript, Summary, Task, User
from app.schemas import (
    MeetingCreate, MeetingResponse, MeetingDetailResponse,
    TaskResponse, SummaryResponse, EmailExportResponse
)
from app.services.storage import storage_service
from app.services.processing import process_meeting

router = APIRouter(prefix="/api/meetings", tags=["meetings"])


# For now, use a demo user. In production, this would come from auth.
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


@router.post("", response_model=MeetingResponse, status_code=201)
async def create_meeting(
    background_tasks: BackgroundTasks,
    title: str = Form(...),
    participants: Optional[str] = Form(None),
    audio_file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    Create a new meeting and upload audio file.
    Enqueues background processing job.
    """
    # Validate file type
    allowed_extensions = {".mp3", ".wav", ".m4a", ".mpeg", ".mp4"}
    file_extension = os.path.splitext(audio_file.filename)[1].lower()
    if file_extension not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type. Allowed: {', '.join(allowed_extensions)}"
        )
    
    # Get or create demo user
    user = get_demo_user(db)
    
    # Create meeting record
    meeting = Meeting(
        user_id=user.id,
        title=title,
        participants=participants,
        status="queued"
    )
    db.add(meeting)
    db.commit()
    db.refresh(meeting)
    
    try:
        # Upload audio file
        storage_url, size_bytes = storage_service.upload_file(
            audio_file.file,
            file_extension.lstrip(".")
        )
        
        # Create audio asset record
        audio_asset = AudioAsset(
            meeting_id=meeting.id,
            s3_url=storage_url,
            format=file_extension.lstrip("."),
            size_bytes=size_bytes
        )
        db.add(audio_asset)
        db.commit()
        
        # Enqueue background processing
        background_tasks.add_task(process_meeting, meeting.id)
        
        return meeting
    
    except Exception as e:
        # Clean up meeting if upload fails
        db.delete(meeting)
        db.commit()
        raise HTTPException(status_code=500, detail=f"Failed to upload file: {str(e)}")


@router.get("", response_model=List[MeetingResponse])
def list_meetings(
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """List meetings for the current user."""
    user = get_demo_user(db)
    
    meetings = db.query(Meeting)\
        .filter(Meeting.user_id == user.id)\
        .order_by(desc(Meeting.created_at))\
        .offset(skip)\
        .limit(limit)\
        .all()
    
    return meetings


@router.get("/{meeting_id}", response_model=MeetingDetailResponse)
def get_meeting(meeting_id: int, db: Session = Depends(get_db)):
    """Get meeting details including summary, decisions, and tasks."""
    user = get_demo_user(db)
    
    meeting = db.query(Meeting).filter(
        Meeting.id == meeting_id,
        Meeting.user_id == user.id
    ).first()
    
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")
    
    # Get summary
    summary = db.query(Summary).filter(Summary.meeting_id == meeting_id).first()
    summary_data = None
    decisions = None
    if summary:
        summary_data = summary.summary_json.get("summary", [])
        decisions = summary.summary_json.get("decisions", [])
    
    # Get tasks
    tasks = db.query(Task).filter(Task.meeting_id == meeting_id).all()
    
    response = MeetingDetailResponse(
        id=meeting.id,
        user_id=meeting.user_id,
        title=meeting.title,
        created_at=meeting.created_at,
        duration_seconds=meeting.duration_seconds,
        status=meeting.status,
        participants=meeting.participants,
        summary=summary_data,
        decisions=decisions,
        tasks=[TaskResponse.model_validate(task) for task in tasks]
    )
    
    return response


@router.get("/{meeting_id}/tasks", response_model=List[TaskResponse])
def get_meeting_tasks(meeting_id: int, db: Session = Depends(get_db)):
    """Get all tasks for a meeting."""
    user = get_demo_user(db)
    
    meeting = db.query(Meeting).filter(
        Meeting.id == meeting_id,
        Meeting.user_id == user.id
    ).first()
    
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")
    
    tasks = db.query(Task).filter(Task.meeting_id == meeting_id).all()
    return tasks


@router.get("/{meeting_id}/export/email", response_model=EmailExportResponse)
def export_meeting_email(meeting_id: int, db: Session = Depends(get_db)):
    """Generate email export for meeting summary and tasks."""
    user = get_demo_user(db)
    
    meeting = db.query(Meeting).filter(
        Meeting.id == meeting_id,
        Meeting.user_id == user.id
    ).first()
    
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")
    
    # Get summary
    summary = db.query(Summary).filter(Summary.meeting_id == meeting_id).first()
    tasks = db.query(Task).filter(Task.meeting_id == meeting_id).all()
    
    # Build email body
    body_lines = [f"Meeting: {meeting.title}", f"Date: {meeting.created_at.strftime('%Y-%m-%d')}", ""]
    
    if summary:
        body_lines.append("SUMMARY:")
        for bullet in summary.summary_json.get("summary", []):
            body_lines.append(f"• {bullet}")
        body_lines.append("")
        
        decisions = summary.summary_json.get("decisions", [])
        if decisions:
            body_lines.append("DECISIONS:")
            for decision in decisions:
                body_lines.append(f"• {decision}")
            body_lines.append("")
    
    if tasks:
        body_lines.append("ACTION ITEMS:")
        for task in tasks:
            status_icon = "✓" if task.status == "done" else "○"
            owner_text = f" ({task.owner})" if task.owner else ""
            due_text = f" - Due: {task.due_date.strftime('%Y-%m-%d')}" if task.due_date else ""
            body_lines.append(f"{status_icon} {task.text}{owner_text}{due_text}")
    
    email_body = "\n".join(body_lines)
    subject = f"Meeting Summary: {meeting.title}"
    
    return EmailExportResponse(subject=subject, body=email_body)


@router.get("/{meeting_id}/transcript")
def get_meeting_transcript(meeting_id: int, db: Session = Depends(get_db)):
    """Get meeting transcript."""
    user = get_demo_user(db)
    
    meeting = db.query(Meeting).filter(
        Meeting.id == meeting_id,
        Meeting.user_id == user.id
    ).first()
    
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")
    
    transcript = db.query(Transcript).filter(Transcript.meeting_id == meeting_id).first()
    
    if not transcript:
        raise HTTPException(status_code=404, detail="Transcript not found")
    
    return {"text": transcript.text, "segments": transcript.segments_json}


@router.get("/{meeting_id}/export/csv")
def export_meeting_csv(meeting_id: int, db: Session = Depends(get_db)):
    """Export meeting tasks as CSV."""
    from fastapi.responses import Response
    
    user = get_demo_user(db)
    
    meeting = db.query(Meeting).filter(
        Meeting.id == meeting_id,
        Meeting.user_id == user.id
    ).first()
    
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")
    
    tasks = db.query(Task).filter(Task.meeting_id == meeting_id).all()
    
    # Build CSV
    import csv
    import io
    
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Task", "Owner", "Due Date", "Status", "Confidence"])
    
    for task in tasks:
        writer.writerow([
            task.text,
            task.owner or "",
            task.due_date.strftime("%Y-%m-%d") if task.due_date else "",
            task.status,
            f"{task.confidence:.2f}"
        ])
    
    csv_content = output.getvalue()
    
    return Response(
        content=csv_content,
        media_type="text/csv",
        headers={
            "Content-Disposition": f"attachment; filename=meeting_{meeting_id}_tasks.csv"
        }
    )

