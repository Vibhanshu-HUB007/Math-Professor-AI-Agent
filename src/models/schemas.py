"""
Pydantic models for API schemas
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from enum import Enum

class DifficultyLevel(str, Enum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"
    JEE = "jee"

class SourceType(str, Enum):
    KNOWLEDGE_BASE = "knowledge_base"
    WEB_SEARCH = "web_search"
    GENERATED = "generated"

class MathQuery(BaseModel):
    question: str = Field(..., description="Mathematical question to solve")
    context: Optional[str] = Field(None, description="Additional context for the problem")
    difficulty_level: Optional[DifficultyLevel] = Field(
        DifficultyLevel.INTERMEDIATE, 
        description="Difficulty level of the problem"
    )
    user_id: Optional[str] = Field(None, description="User identifier for personalization")

class SolutionStep(BaseModel):
    step_number: int = Field(..., description="Step number in the solution")
    description: str = Field(..., description="Description of what this step does")
    formula: Optional[str] = Field(None, description="Mathematical formula used")
    calculation: Optional[str] = Field(None, description="Actual calculation performed")
    result: Optional[str] = Field(None, description="Result of this step")

class MathResponse(BaseModel):
    question: str = Field(..., description="Original question")
    solution: str = Field(..., description="Complete solution explanation")
    steps: List[SolutionStep] = Field(..., description="Step-by-step solution breakdown")
    source_type: SourceType = Field(..., description="Source of the solution")
    confidence_score: float = Field(..., description="Confidence in the solution (0-1)")
    sources: List[str] = Field(default=[], description="Sources used for the solution")
    related_topics: List[str] = Field(default=[], description="Related mathematical topics")
    difficulty_level: DifficultyLevel = Field(..., description="Assessed difficulty level")
    response_id: str = Field(..., description="Unique identifier for this response")

class FeedbackType(str, Enum):
    THUMBS_UP = "thumbs_up"
    THUMBS_DOWN = "thumbs_down"
    CORRECTION = "correction"
    SUGGESTION = "suggestion"

class FeedbackRequest(BaseModel):
    response_id: str = Field(..., description="ID of the response being rated")
    feedback_type: FeedbackType = Field(..., description="Type of feedback")
    rating: Optional[int] = Field(None, ge=1, le=5, description="Rating from 1-5")
    comment: Optional[str] = Field(None, description="Additional feedback comment")
    corrected_solution: Optional[str] = Field(None, description="Corrected solution if applicable")
    user_id: Optional[str] = Field(None, description="User providing feedback")

class FeedbackResponse(BaseModel):
    success: bool = Field(..., description="Whether feedback was processed successfully")
    message: str = Field(..., description="Response message")
    updated_response: Optional[MathResponse] = Field(None, description="Updated response if applicable")

class KnowledgeBaseEntry(BaseModel):
    id: str = Field(..., description="Unique identifier")
    question: str = Field(..., description="Mathematical question")
    solution: str = Field(..., description="Solution explanation")
    steps: List[SolutionStep] = Field(..., description="Solution steps")
    topics: List[str] = Field(..., description="Mathematical topics covered")
    difficulty: DifficultyLevel = Field(..., description="Difficulty level")
    source: str = Field(..., description="Source of the problem")
    embedding: Optional[List[float]] = Field(None, description="Vector embedding")

class SearchResult(BaseModel):
    title: str = Field(..., description="Title of the search result")
    content: str = Field(..., description="Content/snippet from search")
    url: str = Field(..., description="URL of the source")
    relevance_score: float = Field(..., description="Relevance score (0-1)")

class AgentState(BaseModel):
    """State model for the agent workflow"""
    question: str
    context: Optional[str] = None
    difficulty_level: DifficultyLevel = DifficultyLevel.INTERMEDIATE
    kb_results: List[KnowledgeBaseEntry] = []
    search_results: List[SearchResult] = []
    solution: Optional[str] = None
    steps: List[SolutionStep] = []
    source_type: Optional[SourceType] = None
    confidence_score: float = 0.0
    needs_human_review: bool = False
    error_message: Optional[str] = None