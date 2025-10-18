"""
FastAPI application for Math Professor Agent
"""
import os
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import logging
from dotenv import load_dotenv

from src.agent.math_agent import MathAgent
from src.models.schemas import (
    MathQuery, 
    MathResponse, 
    FeedbackRequest, 
    FeedbackResponse
)
from src.guardrails.content_filter import ContentGuardrails
from src.feedback.human_loop import HumanFeedbackManager

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=getattr(logging, os.getenv("LOG_LEVEL", "INFO")))
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Math Professor Agent",
    description="Agentic RAG system for mathematical education",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize components
math_agent = None
guardrails = None
feedback_manager = None

@app.on_event("startup")
async def startup_event():
    """Initialize application components on startup"""
    global math_agent, guardrails, feedback_manager
    
    try:
        logger.info("Initializing Math Agent components...")
        
        # Initialize guardrails
        guardrails = ContentGuardrails()
        
        # Initialize feedback manager
        feedback_manager = HumanFeedbackManager()
        
        # Initialize math agent
        math_agent = MathAgent()
        await math_agent.initialize()
        
        logger.info("Math Agent initialized successfully!")
        
    except Exception as e:
        logger.error(f"Failed to initialize components: {e}")
        raise

@app.get("/")
async def root():
    """Health check endpoint"""
    return {"message": "Math Professor Agent is running!", "status": "healthy"}

@app.post("/solve", response_model=MathResponse)
async def solve_math_problem(query: MathQuery):
    """
    Solve a mathematical problem using the agentic RAG system
    """
    try:
        # Input guardrails
        if not guardrails.validate_input(query.question):
            raise HTTPException(
                status_code=400, 
                detail="Question violates content policy - must be mathematics related"
            )
        
        # Process the query through the math agent
        response = await math_agent.solve_problem(
            question=query.question,
            context=query.context,
            difficulty_level=query.difficulty_level
        )
        
        # Output guardrails
        if not guardrails.validate_output(response.solution):
            raise HTTPException(
                status_code=500,
                detail="Generated response violates content policy"
            )
        
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error solving problem: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/feedback", response_model=FeedbackResponse)
async def submit_feedback(feedback: FeedbackRequest):
    """
    Submit human feedback for continuous improvement
    """
    try:
        result = await feedback_manager.process_feedback(feedback)
        return result
        
    except Exception as e:
        logger.error(f"Error processing feedback: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/knowledge-base/stats")
async def get_kb_stats():
    """Get knowledge base statistics"""
    try:
        stats = await math_agent.get_knowledge_base_stats()
        return stats
    except Exception as e:
        logger.error(f"Error getting KB stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health_check():
    """Detailed health check"""
    try:
        health_status = {
            "status": "healthy",
            "components": {
                "math_agent": math_agent is not None,
                "guardrails": guardrails is not None,
                "feedback_manager": feedback_manager is not None,
            }
        }
        
        if math_agent:
            kb_status = await math_agent.check_knowledge_base_health()
            health_status["components"]["knowledge_base"] = kb_status
            
        return health_status
        
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return {"status": "unhealthy", "error": str(e)}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)