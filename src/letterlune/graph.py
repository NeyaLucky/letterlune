"""LangGraph pipeline: research → draft → refine → finalize."""
from langgraph.graph import StateGraph, MessagesState, START, END
from letterlune.state import DraftState
from langchain_groq import ChatGroq
from letterlune.config import settings
from pydantic import BaseModel, Field
import re


llm = ChatGroq(model="llama-3.3-70b-versatile", api_key=settings.groq_api_key)

class Nodes:
    research_prospect = "research_prospect"
    draft_email = "draft_email"
    refine_tone = "refine_tone"
    finalize = "finalize"

class EmailOutput(BaseModel):
    subject: str = Field(description="Subject")
    body: str = Field(description="Body")

class FinalOutput(BaseModel):
    refined_subject: str = Field(description="Refined subject")
    refined_body: str = Field(description="Refined body")
    score: int = Field(description="Score from 1 to 100")
    score_reasoning: str = Field(description="Reasoning for the score")

def research_prospect(state: DraftState) -> dict:
    prompt = """Given company {company}, role {role}, and pain point {pain_point}, write 2-3 sentences of research context"""
    response = llm.invoke(prompt.format(**state))
    return {"research": response.content}

def draft_email(state: DraftState) -> dict:
    llm_structured = llm.with_structured_output(EmailOutput)
    prompt = """Using this research: {research}, write a cold email for {role} at {company}."""
    draft = llm_structured.invoke(prompt.format(**state))
    return {"draft_subject": draft.subject, "draft_body": draft.body}

def refine_tone(state: DraftState) -> dict:
    llm_structured = llm.with_structured_output(EmailOutput)
    prompt = """Using this draft: {draft_subject}, {draft_body}, refine the tone of the email"""
    refined = llm_structured.invoke(prompt.format(**state))
    return {"draft_subject": refined.subject, "draft_body": refined.body}

def finalize(state: DraftState) -> dict:
    prompt = """Using this draft: {draft_subject}, {draft_body}, 
    rate the email from 1 to 100 and provide reasoning. 
    
    You MUST format your ONLY response exactly like this:
    SUBJECT: [your refined subject]
    BODY: [your refined body]
    SCORE: [your score]
    REASONING: [your reasoning]
    """
    response = llm.invoke(prompt.format(**state))
    text = response.content
    score_match = re.search(r"SCORE:\s*(\d+)", text, re.IGNORECASE)
    score_val = int(score_match.group(1)) if score_match else 0
    return {
        "final_subject": "Streamed Draft", 
        "final_body": text, 
        "score": score_val, 
        "score_reasoning": "See body for reasoning"
    }

graph = StateGraph(DraftState)
graph.add_node(Nodes.research_prospect, research_prospect)
graph.add_node(Nodes.draft_email, draft_email)
graph.add_node(Nodes.refine_tone, refine_tone)
graph.add_node(Nodes.finalize, finalize)
graph.add_edge(START, Nodes.research_prospect)
graph.add_edge(Nodes.research_prospect, Nodes.draft_email)
graph.add_edge(Nodes.draft_email, Nodes.refine_tone)
graph.add_edge(Nodes.refine_tone, Nodes.finalize)
graph.add_edge(Nodes.finalize, END)
graph = graph.compile()

if __name__ == "__main__":
    result = graph.invoke({"company": "Google", "role": "Software Engineer", "pain_point": "I want to work at Google"})
    print(result)

