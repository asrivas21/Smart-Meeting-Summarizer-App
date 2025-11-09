"""
Background processing service for meeting transcription and summarization.
"""
import tempfile
import os
from sqlalchemy.orm import Session
from app.models import Meeting, AudioAsset, Transcript, Summary, Task
from app.services.storage import storage_service
from app.services.ai_client import ai_client
from app.database import SessionLocal
from datetime import datetime


def process_meeting(meeting_id: int):
    """
    Process a meeting: transcribe audio, generate summary, extract tasks.
    This function is designed to be called as a background task.
    
    Args:
        meeting_id: ID of the meeting to process
    """
    db = SessionLocal()
    try:
        # Get meeting
        meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
        if not meeting:
            print(f"Meeting {meeting_id} not found")
            return
        
        # Update status to processing
        meeting.status = "processing"
        db.commit()
        
        # Get audio asset
        audio_asset = db.query(AudioAsset).filter(AudioAsset.meeting_id == meeting_id).first()
        if not audio_asset:
            meeting.status = "failed"
            db.commit()
            print(f"Audio asset not found for meeting {meeting_id}")
            return
        
        # Download audio file
        try:
            audio_content = storage_service.download_file(audio_asset.s3_url)
        except Exception as e:
            meeting.status = "failed"
            db.commit()
            print(f"Failed to download audio: {e}")
            return
        
        # Save to temporary file for Whisper
        with tempfile.NamedTemporaryFile(delete=False, suffix=f".{audio_asset.format}") as temp_file:
            temp_file.write(audio_content)
            temp_file_path = temp_file.name
        
        try:
            # Step 1: Transcribe audio
            print(f"Transcribing audio for meeting {meeting_id}...")
            transcript_result = ai_client.transcribe_audio(temp_file_path)
            
            # Store transcript
            transcript = Transcript(
                meeting_id=meeting_id,
                text=transcript_result["text"],
                segments_json=transcript_result["segments"],
                diarized=False
            )
            db.add(transcript)
            db.commit()
            
            # Step 2: Generate summary and extract tasks
            print(f"Generating summary for meeting {meeting_id}...")
            summary_result = ai_client.summarize_and_extract(
                transcript_result["text"],
                transcript_result["segments"]
            )
            
            # Store summary
            summary_data = {
                "summary": summary_result["summary"],
                "decisions": summary_result["decisions"]
            }
            summary = Summary(
                meeting_id=meeting_id,
                summary_json=summary_data
            )
            db.add(summary)
            db.commit()
            
            # Step 3: Store action items as tasks
            for item in summary_result["action_items"]:
                due_date = None
                if item.get("due_date"):
                    try:
                        # Parse date string (YYYY-MM-DD)
                        due_date = datetime.strptime(item["due_date"], "%Y-%m-%d")
                    except ValueError:
                        pass
                
                task = Task(
                    meeting_id=meeting_id,
                    text=item["task"],
                    owner=item.get("owner"),
                    due_date=due_date,
                    status="open",
                    confidence=item["confidence"]
                )
                db.add(task)
            
            db.commit()
            
            # Update meeting status to completed
            meeting.status = "completed"
            db.commit()
            
            print(f"Successfully processed meeting {meeting_id}")
            
        except Exception as e:
            meeting.status = "failed"
            db.commit()
            print(f"Error processing meeting {meeting_id}: {e}")
            raise
        
        finally:
            # Clean up temporary file
            try:
                os.unlink(temp_file_path)
            except OSError:
                pass
    
    finally:
        db.close()

