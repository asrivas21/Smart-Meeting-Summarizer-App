"""
AI abstraction layer for transcription and LLM summarization.
This module provides a clean interface that can be easily swapped or mocked.
"""
import json
import tempfile
import os
from typing import Dict, List, Optional, Any
import whisper
from openai import OpenAI
from app.config import settings


class AIClient:
    """
    Client for AI services (transcription and LLM).
    Abstracts away vendor-specific implementations.
    """
    
    def __init__(self):
        self.whisper_model = None
        self.llm_client = None
        
        # Initialize Whisper model (lazy loading)
        self._whisper_model_name = settings.whisper_model
        
        # Initialize LLM client if API key is provided
        if settings.llm_api_key:
            self.llm_client = OpenAI(
                api_key=settings.llm_api_key,
                base_url=settings.llm_base_url
            )
    
    def _load_whisper_model(self):
        """Lazy load Whisper model."""
        if self.whisper_model is None:
            self.whisper_model = whisper.load_model(self._whisper_model_name)
    
    def transcribe_audio(self, audio_file_path: str) -> Dict[str, Any]:
        """
        Transcribe audio file using Whisper.
        
        Args:
            audio_file_path: Path to audio file
            
        Returns:
            Dictionary with:
                - text: Full transcript text
                - segments: List of segments with start, end, text
        """
        self._load_whisper_model()
        
        # Run Whisper transcription
        result = self.whisper_model.transcribe(
            audio_file_path,
            verbose=False
        )
        
        # Format segments
        segments = [
            {
                "start": segment["start"],
                "end": segment["end"],
                "text": segment["text"].strip()
            }
            for segment in result.get("segments", [])
        ]
        
        return {
            "text": result["text"].strip(),
            "segments": segments
        }
    
    def summarize_and_extract(
        self, 
        transcript_text: str, 
        segments: Optional[List[Dict]] = None
    ) -> Dict[str, Any]:
        """
        Use LLM to generate summary, decisions, and extract action items.
        
        Args:
            transcript_text: Full transcript text
            segments: Optional list of transcript segments with timestamps
            
        Returns:
            Dictionary with:
                - summary: List of summary bullet points
                - decisions: List of decisions made
                - action_items: List of action items with task, owner, due_date, confidence
        """
        if not self.llm_client:
            # Fallback to mock data if LLM is not configured
            return self._generate_mock_summary()
        
        # Build prompt
        prompt = self._build_extraction_prompt(transcript_text, segments)
        
        # Call LLM with retry logic for JSON validation
        max_retries = 3
        for attempt in range(max_retries):
            try:
                response = self.llm_client.chat.completions.create(
                    model=settings.llm_model,
                    messages=[
                        {
                            "role": "system",
                            "content": "You are a helpful assistant that extracts structured information from meeting transcripts. Always respond with valid JSON."
                        },
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    temperature=0.3,
                    response_format={"type": "json_object"}
                )
                
                # Parse response
                content = response.choices[0].message.content
                result = json.loads(content)
                
                # Validate and normalize structure
                return self._validate_and_normalize_result(result)
                
            except json.JSONDecodeError as e:
                if attempt < max_retries - 1:
                    # Retry with corrective prompt
                    prompt += f"\n\nPrevious response was invalid JSON: {str(e)}. Please ensure your response is valid JSON."
                    continue
                else:
                    raise ValueError(f"Failed to get valid JSON from LLM after {max_retries} attempts: {e}")
            except Exception as e:
                if attempt < max_retries - 1:
                    continue
                else:
                    raise
    
    def _build_extraction_prompt(self, transcript_text: str, segments: Optional[List[Dict]] = None) -> str:
        """Build the prompt for LLM extraction."""
        prompt = f"""Extract structured information from the following meeting transcript.

TRANSCRIPT:
{transcript_text}

Please extract:
1. A concise summary (3-5 bullet points, keep them short and factual)
2. Key decisions made during the meeting
3. Action items with owners and due dates (only extract tasks that are clearly follow-ups or next steps)

IMPORTANT RULES:
- Do NOT hallucinate owners or due dates. If not explicitly mentioned, use null.
- Only include action items that are clearly stated as tasks or next steps.
- Keep summary bullets brief and factual.
- Use a confidence score (0.0 to 1.0) for each action item based on how clear it was in the transcript.

Respond with a JSON object in this exact format:
{{
  "summary": ["bullet point 1", "bullet point 2", ...],
  "decisions": ["decision 1", "decision 2", ...],
  "action_items": [
    {{
      "task": "description of the task",
      "owner": "name if mentioned, or null",
      "due_date": "YYYY-MM-DD or null if not given",
      "confidence": 0.85
    }}
  ]
}}"""
        return prompt
    
    def _validate_and_normalize_result(self, result: Dict[str, Any]) -> Dict[str, Any]:
        """Validate and normalize LLM result to expected schema."""
        # Ensure all required keys exist
        normalized = {
            "summary": result.get("summary", []),
            "decisions": result.get("decisions", []),
            "action_items": result.get("action_items", [])
        }
        
        # Validate action items
        validated_items = []
        for item in normalized["action_items"]:
            validated_item = {
                "task": str(item.get("task", "")),
                "owner": item.get("owner") if item.get("owner") else None,
                "due_date": item.get("due_date") if item.get("due_date") else None,
                "confidence": float(item.get("confidence", 0.5))
            }
            # Clamp confidence to [0, 1]
            validated_item["confidence"] = max(0.0, min(1.0, validated_item["confidence"]))
            validated_items.append(validated_item)
        
        normalized["action_items"] = validated_items
        
        return normalized
    
    def _generate_mock_summary(self) -> Dict[str, Any]:
        """Generate mock summary for testing when LLM is not configured."""
        return {
            "summary": [
                "Team discussed project timeline and resource allocation",
                "Reviewed current progress and identified blockers",
                "Agreed on next steps for sprint planning"
            ],
            "decisions": [
                "Extend project deadline by one week",
                "Assign additional developer to frontend team"
            ],
            "action_items": [
                {
                    "task": "Update project timeline document",
                    "owner": None,
                    "due_date": None,
                    "confidence": 0.7
                },
                {
                    "task": "Schedule follow-up meeting for next week",
                    "owner": None,
                    "due_date": None,
                    "confidence": 0.8
                }
            ]
        }


# Global AI client instance
ai_client = AIClient()

