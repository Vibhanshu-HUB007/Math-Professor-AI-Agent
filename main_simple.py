"""
Simplified FastAPI application for Math Professor Agent
"""
import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
import logging
from dotenv import load_dotenv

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

# Simple models for testing


class MathQuery(BaseModel):
    question: str
    context: Optional[str] = None
    difficulty_level: Optional[str] = "intermediate"


class MathResponse(BaseModel):
    question: str
    solution: str
    steps: List[dict] = []
    source_type: str = "generated"
    confidence_score: float = 0.8
    sources: List[str] = []
    related_topics: List[str] = []
    difficulty_level: str = "intermediate"
    response_id: str = "demo_123"


class FeedbackRequest(BaseModel):
    response_id: str
    feedback_type: str
    rating: Optional[int] = None
    comment: Optional[str] = None


class FeedbackResponse(BaseModel):
    success: bool
    message: str


@app.get("/")
async def root():
    """Health check endpoint"""
    return {"message": "Math Professor Agent is running!", "status": "healthy"}


@app.post("/solve", response_model=MathResponse)
async def solve_math_problem(query: MathQuery):
    """
    Solve a mathematical problem (simplified version for demo)
    """
    try:
        # Simple demo response
        if "derivative" in query.question.lower():
            solution = """
            To find the derivative of a function, we use differentiation rules:
            
            1. **Power Rule**: d/dx(x^n) = nx^(n-1)
            2. **Constant Rule**: d/dx(c) = 0
            3. **Sum Rule**: d/dx(f + g) = f' + g'
            
            For f(x) = 3x² + 2x - 1:
            - d/dx(3x²) = 6x
            - d/dx(2x) = 2
            - d/dx(-1) = 0
            - Therefore, f'(x) = 6x + 2
            """

            steps = [
                {"step_number": 1, "description": "Apply power rule to 3x²", "result": "6x"},
                {"step_number": 2, "description": "Apply power rule to 2x", "result": "2"},
                {"step_number": 3, "description": "Derivative of constant -1",
                    "result": "0"},
                {"step_number": 4, "description": "Combine results",
                    "result": "f'(x) = 6x + 2"}
            ]

            return MathResponse(
                question=query.question,
                solution=solution,
                steps=steps,
                source_type="knowledge_base",
                confidence_score=0.9,
                related_topics=["calculus", "derivatives", "power_rule"],
                difficulty_level=query.difficulty_level
            )

        elif "quadratic" in query.question.lower() or "x²" in query.question or "x^2" in query.question:
            solution = """
            To solve a quadratic equation of the form ax² + bx + c = 0, we can use several methods:
            
            1. **Factoring Method**: Look for two numbers that multiply to give 'ac' and add to give 'b'
            2. **Quadratic Formula**: x = (-b ± √(b² - 4ac)) / (2a)
            3. **Completing the Square**: Rewrite the equation in the form (x + p)² = q
            
            For the equation x² - 5x + 6 = 0:
            - We can factor this as (x - 2)(x - 3) = 0
            - Therefore, x = 2 or x = 3
            """

            steps = [
                {"step_number": 1, "description": "Identify the quadratic equation",
                    "result": "x² - 5x + 6 = 0"},
                {"step_number": 2, "description": "Factor the equation",
                    "result": "(x - 2)(x - 3) = 0"},
                {"step_number": 3, "description": "Solve for x",
                    "result": "x = 2 or x = 3"}
            ]

            return MathResponse(
                question=query.question,
                solution=solution,
                steps=steps,
                source_type="knowledge_base",
                confidence_score=0.9,
                related_topics=["algebra", "quadratic_equations", "factoring"],
                difficulty_level=query.difficulty_level
            )

        else:
            # Generic mathematical response
            solution = f"""
            I understand you're asking about: "{query.question}"
            
            This appears to be a mathematical problem. Here's a general approach:
            
            1. **Identify** what type of mathematical problem this is
            2. **Recall** the relevant formulas and methods
            3. **Apply** the appropriate technique step by step
            4. **Verify** your answer makes sense
            
            For more specific help, please provide more details about the problem type.
            """

            return MathResponse(
                question=query.question,
                solution=solution,
                steps=[{"step_number": 1, "description": "Analyze the problem",
                        "result": "Problem identified"}],
                source_type="generated",
                confidence_score=0.6,
                related_topics=["mathematics"],
                difficulty_level=query.difficulty_level
            )

    except Exception as e:
        logger.error(f"Error solving problem: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/feedback", response_model=FeedbackResponse)
async def submit_feedback(feedback: FeedbackRequest):
    """
    Submit human feedback (simplified version for demo)
    """
    try:
        logger.info(
            f"Received feedback: {feedback.feedback_type} for response {feedback.response_id}")

        return FeedbackResponse(
            success=True,
            message="Thank you for your feedback! It helps us improve."
        )

    except Exception as e:
        logger.error(f"Error processing feedback: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/health")
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "message": "Math Professor Agent (Simplified) is running",
        "components": {
            "api": True,
            "cors": True,
            "logging": True
        }
    }


@app.get("/demo")
async def demo_info():
    """Demo information"""
    return {
        "message": "Math Professor Agent Demo",
        "features": [
            "Mathematical problem solving",
            "Step-by-step explanations",
            "Multiple solution methods",
            "Feedback collection",
            "Educational focus"
        ],
        "sample_questions": [
            "Solve x² - 5x + 6 = 0",
            "Find the derivative of f(x) = 3x² + 2x - 1",
            "Calculate the area of a triangle with base 8 cm and height 6 cm"
        ]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
