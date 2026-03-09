from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import sys, os

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from agent.business_agent import run_agent

app = FastAPI(
    title="Business AI Agent API",
    description="AI-powered business analyst that answers questions about sales, invoices, customers and products.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatMessage(BaseModel):
    role: str   # "user" or "assistant"
    content: str

class QueryRequest(BaseModel):
    query: str
    chat_history: Optional[List[ChatMessage]] = []

class QueryResponse(BaseModel):
    answer: str
    query: str

@app.get("/")
def root():
    return {"message": "Business AI Agent is running 🚀", "docs": "/docs"}

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/ask", response_model=QueryResponse)
def ask_agent(request: QueryRequest):
    try:
        history = [
            {"role": m.role, "content": m.content}
            for m in (request.chat_history or [])
        ]
        answer = run_agent(request.query, history)
        return QueryResponse(answer=answer, query=request.query)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/sample-questions")
def sample_questions():
    return {
        "questions": [
            "Generate an executive report",
            "What were the top 3 products by revenue in Q1?",
            "Which customers have overdue invoices?",
            "Show me customers at risk of churning",
            "How did sales perform this month vs last month?",
            "Which products are low on stock?",
        ]
    }
