"""
Tests for AI client abstraction layer.
"""
import pytest
from app.services.ai_client import AIClient


def test_validate_and_normalize_result():
    """Test result validation and normalization."""
    client = AIClient()
    
    # Test valid result
    valid_result = {
        "summary": ["bullet 1", "bullet 2"],
        "decisions": ["decision 1"],
        "action_items": [
            {
                "task": "Do something",
                "owner": "John",
                "due_date": "2024-01-01",
                "confidence": 0.8
            }
        ]
    }
    
    normalized = client._validate_and_normalize_result(valid_result)
    assert len(normalized["summary"]) == 2
    assert len(normalized["decisions"]) == 1
    assert len(normalized["action_items"]) == 1
    assert normalized["action_items"][0]["confidence"] == 0.8
    
    # Test missing fields
    incomplete_result = {
        "summary": [],
        "decisions": [],
        "action_items": []
    }
    
    normalized = client._validate_and_normalize_result(incomplete_result)
    assert normalized["summary"] == []
    assert normalized["decisions"] == []
    assert normalized["action_items"] == []
    
    # Test confidence clamping
    result_with_bad_confidence = {
        "summary": [],
        "decisions": [],
        "action_items": [
            {
                "task": "Task",
                "owner": None,
                "due_date": None,
                "confidence": 1.5  # Should be clamped to 1.0
            }
        ]
    }
    
    normalized = client._validate_and_normalize_result(result_with_bad_confidence)
    assert normalized["action_items"][0]["confidence"] == 1.0

