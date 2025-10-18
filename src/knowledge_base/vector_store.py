"""
Vector database implementation using Qdrant for mathematical knowledge base
"""
import os
import uuid
import logging
from typing import List, Dict, Any, Optional
from qdrant_client import QdrantClient
from qdrant_client.http import models
from sentence_transformers import SentenceTransformer
import pandas as pd
import json

from src.models.schemas import KnowledgeBaseEntry, DifficultyLevel

logger = logging.getLogger(__name__)

class MathKnowledgeBase:
    """
    Vector database for storing and retrieving mathematical problems and solutions
    """
    
    def __init__(self):
        self.client = None
        self.encoder = None
        self.collection_name = "math_problems"
        self.vector_size = 384  # all-MiniLM-L6-v2 embedding size
        
    async def initialize(self):
        """Initialize the vector database and embedding model"""
        try:
            # Initialize Qdrant client
            qdrant_url = os.getenv("QDRANT_URL", "http://localhost:6333")
            qdrant_api_key = os.getenv("QDRANT_API_KEY")
            
            if qdrant_api_key:
                self.client = QdrantClient(url=qdrant_url, api_key=qdrant_api_key)
            else:
                self.client = QdrantClient(url=qdrant_url)
            
            # Initialize sentence transformer for embeddings
            self.encoder = SentenceTransformer('all-MiniLM-L6-v2')
            
            # Create collection if it doesn't exist
            await self._create_collection()
            
            # Load initial dataset if collection is empty
            if await self._is_collection_empty():
                await self._load_initial_dataset()
            
            logger.info("Math Knowledge Base initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize knowledge base: {e}")
            raise
    
    async def _create_collection(self):
        """Create the Qdrant collection for math problems"""
        try:
            collections = self.client.get_collections().collections
            collection_exists = any(col.name == self.collection_name for col in collections)
            
            if not collection_exists:
                self.client.create_collection(
                    collection_name=self.collection_name,
                    vectors_config=models.VectorParams(
                        size=self.vector_size,
                        distance=models.Distance.COSINE
                    )
                )
                logger.info(f"Created collection: {self.collection_name}")
            else:
                logger.info(f"Collection {self.collection_name} already exists")
                
        except Exception as e:
            logger.error(f"Error creating collection: {e}")
            raise
    
    async def _is_collection_empty(self) -> bool:
        """Check if the collection is empty"""
        try:
            info = self.client.get_collection(self.collection_name)
            return info.points_count == 0
        except Exception as e:
            logger.error(f"Error checking collection status: {e}")
            return True
    
    async def _load_initial_dataset(self):
        """Load initial mathematical dataset into the knowledge base"""
        try:
            # Sample mathematical problems dataset
            initial_problems = [
                {
                    "question": "Solve the quadratic equation x² - 5x + 6 = 0",
                    "solution": "To solve x² - 5x + 6 = 0, we can factor or use the quadratic formula. Factoring: (x - 2)(x - 3) = 0, so x = 2 or x = 3.",
                    "steps": [
                        {"step_number": 1, "description": "Identify the quadratic equation", "formula": "ax² + bx + c = 0", "calculation": "x² - 5x + 6 = 0", "result": "a=1, b=-5, c=6"},
                        {"step_number": 2, "description": "Factor the quadratic", "formula": "(x - p)(x - q) = 0", "calculation": "(x - 2)(x - 3) = 0", "result": "Factored form"},
                        {"step_number": 3, "description": "Solve for x", "formula": "x - p = 0 or x - q = 0", "calculation": "x - 2 = 0 or x - 3 = 0", "result": "x = 2 or x = 3"}
                    ],
                    "topics": ["algebra", "quadratic equations", "factoring"],
                    "difficulty": "intermediate",
                    "source": "standard_curriculum"
                },
                {
                    "question": "Find the derivative of f(x) = 3x² + 2x - 1",
                    "solution": "Using the power rule, the derivative of f(x) = 3x² + 2x - 1 is f'(x) = 6x + 2.",
                    "steps": [
                        {"step_number": 1, "description": "Apply power rule to each term", "formula": "d/dx(ax^n) = nax^(n-1)", "calculation": "d/dx(3x²) = 6x", "result": "6x"},
                        {"step_number": 2, "description": "Derivative of linear term", "formula": "d/dx(ax) = a", "calculation": "d/dx(2x) = 2", "result": "2"},
                        {"step_number": 3, "description": "Derivative of constant", "formula": "d/dx(c) = 0", "calculation": "d/dx(-1) = 0", "result": "0"},
                        {"step_number": 4, "description": "Combine results", "formula": "f'(x) = sum of derivatives", "calculation": "6x + 2 + 0", "result": "f'(x) = 6x + 2"}
                    ],
                    "topics": ["calculus", "derivatives", "power rule"],
                    "difficulty": "intermediate",
                    "source": "standard_curriculum"
                },
                {
                    "question": "Calculate the area of a triangle with base 8 cm and height 6 cm",
                    "solution": "The area of a triangle is calculated using the formula A = (1/2) × base × height. A = (1/2) × 8 × 6 = 24 cm².",
                    "steps": [
                        {"step_number": 1, "description": "Identify the formula", "formula": "A = (1/2) × b × h", "calculation": "A = (1/2) × base × height", "result": "Formula identified"},
                        {"step_number": 2, "description": "Substitute values", "formula": "A = (1/2) × 8 × 6", "calculation": "A = (1/2) × 8 × 6", "result": "Values substituted"},
                        {"step_number": 3, "description": "Calculate the result", "formula": "A = 4 × 6", "calculation": "A = 24", "result": "A = 24 cm²"}
                    ],
                    "topics": ["geometry", "area", "triangles"],
                    "difficulty": "beginner",
                    "source": "standard_curriculum"
                },
                {
                    "question": "Find the probability of rolling a sum of 7 with two dice",
                    "solution": "There are 6 ways to get a sum of 7: (1,6), (2,5), (3,4), (4,3), (5,2), (6,1). Total outcomes = 36. Probability = 6/36 = 1/6.",
                    "steps": [
                        {"step_number": 1, "description": "Identify favorable outcomes", "formula": "Sum = 7", "calculation": "(1,6), (2,5), (3,4), (4,3), (5,2), (6,1)", "result": "6 favorable outcomes"},
                        {"step_number": 2, "description": "Calculate total outcomes", "formula": "6 × 6", "calculation": "6 × 6 = 36", "result": "36 total outcomes"},
                        {"step_number": 3, "description": "Calculate probability", "formula": "P = favorable/total", "calculation": "P = 6/36 = 1/6", "result": "P = 1/6 ≈ 0.167"}
                    ],
                    "topics": ["probability", "dice", "combinatorics"],
                    "difficulty": "intermediate",
                    "source": "standard_curriculum"
                },
                {
                    "question": "Solve the system of equations: 2x + 3y = 12 and x - y = 1",
                    "solution": "Using substitution method: From x - y = 1, we get x = y + 1. Substituting into 2x + 3y = 12: 2(y + 1) + 3y = 12, which gives y = 2 and x = 3.",
                    "steps": [
                        {"step_number": 1, "description": "Solve for x in terms of y", "formula": "x - y = 1", "calculation": "x = y + 1", "result": "x = y + 1"},
                        {"step_number": 2, "description": "Substitute into first equation", "formula": "2x + 3y = 12", "calculation": "2(y + 1) + 3y = 12", "result": "2y + 2 + 3y = 12"},
                        {"step_number": 3, "description": "Solve for y", "formula": "5y + 2 = 12", "calculation": "5y = 10", "result": "y = 2"},
                        {"step_number": 4, "description": "Find x", "formula": "x = y + 1", "calculation": "x = 2 + 1", "result": "x = 3"}
                    ],
                    "topics": ["algebra", "systems of equations", "substitution method"],
                    "difficulty": "intermediate",
                    "source": "standard_curriculum"
                }
            ]
            
            # Add problems to the knowledge base
            for problem_data in initial_problems:
                entry = KnowledgeBaseEntry(
                    id=str(uuid.uuid4()),
                    question=problem_data["question"],
                    solution=problem_data["solution"],
                    steps=[
                        {
                            "step_number": step["step_number"],
                            "description": step["description"],
                            "formula": step.get("formula"),
                            "calculation": step.get("calculation"),
                            "result": step.get("result")
                        }
                        for step in problem_data["steps"]
                    ],
                    topics=problem_data["topics"],
                    difficulty=DifficultyLevel(problem_data["difficulty"]),
                    source=problem_data["source"]
                )
                
                await self.add_entry(entry)
            
            logger.info(f"Loaded {len(initial_problems)} initial problems into knowledge base")
            
        except Exception as e:
            logger.error(f"Error loading initial dataset: {e}")
            raise
    
    async def add_entry(self, entry: KnowledgeBaseEntry) -> str:
        """Add a new entry to the knowledge base"""
        try:
            # Generate embedding for the question
            embedding = self.encoder.encode(entry.question).tolist()
            
            # Prepare payload
            payload = {
                "question": entry.question,
                "solution": entry.solution,
                "steps": [step.dict() for step in entry.steps],
                "topics": entry.topics,
                "difficulty": entry.difficulty.value,
                "source": entry.source
            }
            
            # Insert into Qdrant
            self.client.upsert(
                collection_name=self.collection_name,
                points=[
                    models.PointStruct(
                        id=entry.id,
                        vector=embedding,
                        payload=payload
                    )
                ]
            )
            
            logger.info(f"Added entry to knowledge base: {entry.id}")
            return entry.id
            
        except Exception as e:
            logger.error(f"Error adding entry to knowledge base: {e}")
            raise
    
    async def search_similar(self, query: str, limit: int = 5, score_threshold: float = 0.7) -> List[KnowledgeBaseEntry]:
        """Search for similar problems in the knowledge base"""
        try:
            # Generate embedding for the query
            query_embedding = self.encoder.encode(query).tolist()
            
            # Search in Qdrant
            search_results = self.client.search(
                collection_name=self.collection_name,
                query_vector=query_embedding,
                limit=limit,
                score_threshold=score_threshold
            )
            
            # Convert results to KnowledgeBaseEntry objects
            entries = []
            for result in search_results:
                payload = result.payload
                entry = KnowledgeBaseEntry(
                    id=str(result.id),
                    question=payload["question"],
                    solution=payload["solution"],
                    steps=payload["steps"],
                    topics=payload["topics"],
                    difficulty=DifficultyLevel(payload["difficulty"]),
                    source=payload["source"]
                )
                entries.append(entry)
            
            logger.info(f"Found {len(entries)} similar entries for query: {query[:50]}...")
            return entries
            
        except Exception as e:
            logger.error(f"Error searching knowledge base: {e}")
            return []
    
    async def get_stats(self) -> Dict[str, Any]:
        """Get knowledge base statistics"""
        try:
            info = self.client.get_collection(self.collection_name)
            
            # Get sample of entries to analyze topics and difficulty distribution
            sample_results = self.client.scroll(
                collection_name=self.collection_name,
                limit=100
            )[0]
            
            topics_count = {}
            difficulty_count = {}
            
            for point in sample_results:
                payload = point.payload
                
                # Count topics
                for topic in payload.get("topics", []):
                    topics_count[topic] = topics_count.get(topic, 0) + 1
                
                # Count difficulty levels
                difficulty = payload.get("difficulty", "unknown")
                difficulty_count[difficulty] = difficulty_count.get(difficulty, 0) + 1
            
            return {
                "total_entries": info.points_count,
                "vector_size": info.config.params.vectors.size,
                "topics_distribution": topics_count,
                "difficulty_distribution": difficulty_count,
                "collection_status": "healthy"
            }
            
        except Exception as e:
            logger.error(f"Error getting knowledge base stats: {e}")
            return {"error": str(e)}
    
    async def health_check(self) -> bool:
        """Check if the knowledge base is healthy"""
        try:
            info = self.client.get_collection(self.collection_name)
            return info.status == models.CollectionStatus.GREEN
        except Exception as e:
            logger.error(f"Knowledge base health check failed: {e}")
            return False