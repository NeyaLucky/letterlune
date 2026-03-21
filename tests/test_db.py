"""Tests for database persistence."""
import pytest
from letterlune.db import init_db, save_draft
from letterlune.config import settings
import aiosqlite

@pytest.fixture
async def test_db(tmp_path):
    test_db_path = str(tmp_path / "test.db")
    settings.db_path = test_db_path
    await init_db()
    yield test_db_path

async def test_save_draft_inserts_row(test_db):
    state = {
        "company": "TestCo",
        "role": "CTO",
        "pain_point": "bugs",
        "research": "Some research",
        "draft_subject": "Hello",
        "draft_body": "Body text",
        "final_subject": "Final Hello",
        "final_body": "Final body",
        "score": 90,
        "score_reasoning": "Good email"
    }
    
    await save_draft(state)
    
    async with aiosqlite.connect(test_db) as db:
        async with db.execute("SELECT company, score FROM drafts") as cursor:
            row = await cursor.fetchone()
    
    assert row is not None
    assert row[0] == "TestCo"
    assert row[1] == 90
