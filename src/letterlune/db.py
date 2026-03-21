"""Database layer — aiosqlite persistence for completed drafts."""
import aiosqlite
from letterlune.config import settings
from letterlune.state import DraftState

async def init_db():
    async with aiosqlite.connect(settings.db_path) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS drafts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                company TEXT NOT NULL,
                role TEXT NOT NULL,
                pain_point TEXT NOT NULL,
                research TEXT,
                draft_subject TEXT,
                draft_body TEXT,
                final_subject TEXT,
                final_body TEXT, 
                score INTEGER,
                score_reasoning TEXT
                )
            """)
        await db.commit()

async def save_draft(state: DraftState):
    async with aiosqlite.connect(settings.db_path) as db:
        await db.execute("""
            INSERT INTO drafts (
                company, role, pain_point, research, draft_subject, draft_body, final_subject, final_body, score, score_reasoning
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                state["company"], 
                state["role"], 
                state["pain_point"], 
                state["research"], 
                state["draft_subject"], 
                state["draft_body"], 
                state["final_subject"], 
                state["final_body"], 
                state["score"], 
                state["score_reasoning"]
                ))
        await db.commit()


    



