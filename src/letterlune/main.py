"""FastAPI application — HTTP endpoints."""

from fastapi import FastAPI
from letterlune.graph import graph
from pydantic import BaseModel
from fastapi.responses import StreamingResponse
from letterlune.db import init_db, save_draft
from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield

app = FastAPI(title="LetterLune", version="0.1.0", lifespan=lifespan)

class DraftRequest(BaseModel):
    company: str
    role: str
    pain_point: str


@app.get("/health")
async def health():
    return {"status": "ok"}

@app.post("/draft")
async def draft(request: DraftRequest):
    result = graph.invoke({
        "company": request.company, 
        "role": request.role, 
        "pain_point": request.pain_point
    })
    await save_draft(result)
    return {
        "subject": result["final_subject"], 
        "body": result["final_body"], 
        "score": result["score"]}

@app.post("/draft/stream")
async def draft_stream(request: DraftRequest):
    async def generate_events():
        input_data = {
            "company": request.company,
            "role": request.role,
            "pain_point": request.pain_point
        }
        async for event in graph.astream_events(input_data, version="v2"):
            if event["event"] == "on_chat_model_stream":
                if event["metadata"].get("langgraph_node") == "finalize":
                    chunk_text = event["data"]["chunk"].content
                    if chunk_text:
                        yield f"data: {chunk_text}\n\n"
            elif event["event"] == "on_chain_end" and event["name"] == "LangGraph":
                final_state = event["data"]["output"]
                await save_draft(final_state)
        yield "data: [DONE]\n\n"
    return StreamingResponse(generate_events(), media_type="text/event-stream")