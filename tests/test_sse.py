"""Tests for SSE streaming format."""

import pytest
from fastapi.testclient import TestClient
from letterlune.main import app
from unittest.mock import patch

@pytest.fixture
def client():
    with patch("letterlune.db.save_draft"):
        yield TestClient(app)

class FakeChunk:
    def __init__(self, content):
        self.content = content

def test_draft_stream_see_format(client):
    async def fake_stream(*args, **kwargs):
        content = "Hello, testing!"
        yield {
            "event": "on_chat_model_stream",
            "metadata": {"langgraph_node": "finalize"},
            "data": {"chunk": FakeChunk(content)}
        }
    with patch("letterlune.graph.graph.astream_events", side_effect=fake_stream):
        response = client.post(
            "/draft/stream", 
            json={
                "company": "Test", 
                "role": "Tester", 
                "pain_point": "Bugs"})
        assert response.status_code == 200
        assert response.headers["content-type"] == "text/event-stream; charset=utf-8"

        content = response.text
        assert "data: Hello, testing!\n\n" in content
        assert "data: [DONE]\n\n" in content
        


        
        
        
