"""Tests for the LangGraph pipeline nodes."""
import pytest
from unittest.mock import patch, MagicMock
from letterlune.graph import research_prospect

def test_research_prospect_updates_state():
    fake_response = MagicMock()
    fake_response.content = "This is fake research about the company."
    
    with patch("letterlune.graph.llm") as mock_llm:
        mock_llm.invoke.return_value = fake_response
        
        result = research_prospect({
            "company": "TestCo",
            "role": "CTO",
            "pain_point": "slow builds"
        })
    
    assert "research" in result
    assert result["research"] == "This is fake research about the company."
