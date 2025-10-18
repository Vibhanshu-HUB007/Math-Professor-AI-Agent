"""
Human-in-the-Loop feedback mechanism for continuous improvement
"""
import os
import json
import uuid
import logging
from datetime import datetime
from typing import Dict, Any, List, Optional
from pathlib import Path
import sqlite3
import asyncio

from src.models.schemas import (
    FeedbackRequest, FeedbackResponse, FeedbackType,
    MathResponse, SolutionStep
)

logger = logging.getLogger(__name__)

class HumanFeedbackManager:
    """
    Manages human feedback collection and processing for continuous improvement
    """
    
    def __init__(self):
        self.db_path = "feedback.db"
        self.feedback_threshold = float(os.getenv("FEEDBACK_THRESHOLD", 0.7))
        self.auto_approve_threshold = float(os.getenv("AUTO_APPROVE_THRESHOLD", 0.9))
        self._initialize_database()
    
    def _initialize_database(self):
        """Initialize SQLite database for feedback storage"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Create feedback table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS feedback (
                    id TEXT PRIMARY KEY,
                    response_id TEXT NOT NULL,
                    feedback_type TEXT NOT NULL,
                    rating INTEGER,
                    comment TEXT,
                    corrected_solution TEXT,
                    user_id TEXT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    processed BOOLEAN DEFAULT FALSE
                )
            """)
            
            # Create response improvements table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS response_improvements (
                    id TEXT PRIMARY KEY,
                    original_response_id TEXT NOT NULL,
                    improved_solution TEXT NOT NULL,
                    improvement_reason TEXT,
                    feedback_ids TEXT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Create feedback analytics table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS feedback_analytics (
                    id TEXT PRIMARY KEY,
                    date DATE NOT NULL,
                    total_feedback INTEGER DEFAULT 0,
                    positive_feedback INTEGER DEFAULT 0,
                    negative_feedback INTEGER DEFAULT 0,
                    average_rating REAL DEFAULT 0.0,
                    improvement_suggestions INTEGER DEFAULT 0
                )
            """)
            
            conn.commit()
            conn.close()
            
            logger.info("Feedback database initialized successfully")
            
        except Exception as e:
            logger.error(f"Error initializing feedback database: {e}")
            raise
    
    async def process_feedback(self, feedback: FeedbackRequest) -> FeedbackResponse:
        """
        Process incoming human feedback
        """
        try:
            # Store feedback in database
            feedback_id = await self._store_feedback(feedback)
            
            # Analyze feedback and determine if response needs improvement
            needs_improvement = await self._analyze_feedback(feedback)
            
            response_data = {
                "success": True,
                "message": "Feedback processed successfully",
                "updated_response": None
            }
            
            if needs_improvement:
                # Generate improved response if needed
                improved_response = await self._generate_improved_response(feedback)
                if improved_response:
                    response_data["updated_response"] = improved_response
                    response_data["message"] = "Feedback processed and response improved"
            
            # Update analytics
            await self._update_analytics(feedback)
            
            return FeedbackResponse(**response_data)
            
        except Exception as e:
            logger.error(f"Error processing feedback: {e}")
            return FeedbackResponse(
                success=False,
                message=f"Error processing feedback: {str(e)}"
            )
    
    async def _store_feedback(self, feedback: FeedbackRequest) -> str:
        """Store feedback in the database"""
        try:
            feedback_id = str(uuid.uuid4())
            
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT INTO feedback (
                    id, response_id, feedback_type, rating, comment, 
                    corrected_solution, user_id
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                feedback_id,
                feedback.response_id,
                feedback.feedback_type.value,
                feedback.rating,
                feedback.comment,
                feedback.corrected_solution,
                feedback.user_id
            ))
            
            conn.commit()
            conn.close()
            
            logger.info(f"Stored feedback: {feedback_id}")
            return feedback_id
            
        except Exception as e:
            logger.error(f"Error storing feedback: {e}")
            raise
    
    async def _analyze_feedback(self, feedback: FeedbackRequest) -> bool:
        """
        Analyze feedback to determine if response needs improvement
        """
        try:
            # Get all feedback for this response
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT feedback_type, rating, comment, corrected_solution
                FROM feedback 
                WHERE response_id = ?
            """, (feedback.response_id,))
            
            all_feedback = cursor.fetchall()
            conn.close()
            
            if not all_feedback:
                return False
            
            # Analyze feedback patterns
            negative_count = sum(1 for f in all_feedback if f[0] in ['thumbs_down', 'correction'])
            total_count = len(all_feedback)
            
            # Calculate average rating
            ratings = [f[1] for f in all_feedback if f[1] is not None]
            avg_rating = sum(ratings) / len(ratings) if ratings else 0
            
            # Check if improvement is needed
            negative_ratio = negative_count / total_count
            
            needs_improvement = (
                negative_ratio > 0.3 or  # More than 30% negative feedback
                avg_rating < 3.0 or      # Average rating below 3
                feedback.feedback_type == FeedbackType.CORRECTION or
                feedback.corrected_solution is not None
            )
            
            logger.info(f"Feedback analysis for {feedback.response_id}: "
                       f"negative_ratio={negative_ratio:.2f}, avg_rating={avg_rating:.2f}, "
                       f"needs_improvement={needs_improvement}")
            
            return needs_improvement
            
        except Exception as e:
            logger.error(f"Error analyzing feedback: {e}")
            return False
    
    async def _generate_improved_response(self, feedback: FeedbackRequest) -> Optional[MathResponse]:
        """
        Generate an improved response based on feedback
        """
        try:
            # This is a simplified implementation
            # In a real system, you would use the feedback to retrain or adjust the model
            
            if feedback.corrected_solution:
                # Use the corrected solution provided by human
                improved_response = MathResponse(
                    question="",  # Would need to retrieve original question
                    solution=feedback.corrected_solution,
                    steps=self._parse_corrected_steps(feedback.corrected_solution),
                    source_type="human_corrected",
                    confidence_score=0.95,  # High confidence for human corrections
                    sources=["human_feedback"],
                    related_topics=[],
                    difficulty_level="intermediate",
                    response_id=str(uuid.uuid4())
                )
                
                # Store the improvement
                await self._store_improvement(feedback.response_id, improved_response, feedback.comment)
                
                return improved_response
            
            return None
            
        except Exception as e:
            logger.error(f"Error generating improved response: {e}")
            return None
    
    def _parse_corrected_steps(self, corrected_solution: str) -> List[SolutionStep]:
        """Parse corrected solution into steps"""
        # Simplified step parsing
        steps = []
        lines = corrected_solution.split('\n')
        step_number = 1
        
        for line in lines:
            line = line.strip()
            if line and len(line) > 10:  # Meaningful content
                step = SolutionStep(
                    step_number=step_number,
                    description=line,
                    formula=None,
                    calculation=None,
                    result=None
                )
                steps.append(step)
                step_number += 1
        
        return steps if steps else [SolutionStep(
            step_number=1,
            description=corrected_solution,
            formula=None,
            calculation=None,
            result=None
        )]
    
    async def _store_improvement(self, original_response_id: str, improved_response: MathResponse, reason: str):
        """Store response improvement in database"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT INTO response_improvements (
                    id, original_response_id, improved_solution, improvement_reason
                ) VALUES (?, ?, ?, ?)
            """, (
                str(uuid.uuid4()),
                original_response_id,
                improved_response.solution,
                reason
            ))
            
            conn.commit()
            conn.close()
            
            logger.info(f"Stored improvement for response: {original_response_id}")
            
        except Exception as e:
            logger.error(f"Error storing improvement: {e}")
    
    async def _update_analytics(self, feedback: FeedbackRequest):
        """Update feedback analytics"""
        try:
            today = datetime.now().date()
            
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Get or create today's analytics record
            cursor.execute("""
                SELECT id, total_feedback, positive_feedback, negative_feedback, 
                       average_rating, improvement_suggestions
                FROM feedback_analytics 
                WHERE date = ?
            """, (today,))
            
            result = cursor.fetchone()
            
            if result:
                # Update existing record
                analytics_id, total, positive, negative, avg_rating, improvements = result
                
                new_total = total + 1
                new_positive = positive + (1 if feedback.feedback_type == FeedbackType.THUMBS_UP else 0)
                new_negative = negative + (1 if feedback.feedback_type == FeedbackType.THUMBS_DOWN else 0)
                new_improvements = improvements + (1 if feedback.feedback_type == FeedbackType.CORRECTION else 0)
                
                # Calculate new average rating
                if feedback.rating:
                    new_avg_rating = ((avg_rating * total) + feedback.rating) / new_total
                else:
                    new_avg_rating = avg_rating
                
                cursor.execute("""
                    UPDATE feedback_analytics 
                    SET total_feedback = ?, positive_feedback = ?, negative_feedback = ?,
                        average_rating = ?, improvement_suggestions = ?
                    WHERE id = ?
                """, (new_total, new_positive, new_negative, new_avg_rating, new_improvements, analytics_id))
                
            else:
                # Create new record
                cursor.execute("""
                    INSERT INTO feedback_analytics (
                        id, date, total_feedback, positive_feedback, negative_feedback,
                        average_rating, improvement_suggestions
                    ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    str(uuid.uuid4()),
                    today,
                    1,
                    1 if feedback.feedback_type == FeedbackType.THUMBS_UP else 0,
                    1 if feedback.feedback_type == FeedbackType.THUMBS_DOWN else 0,
                    feedback.rating or 0.0,
                    1 if feedback.feedback_type == FeedbackType.CORRECTION else 0
                ))
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            logger.error(f"Error updating analytics: {e}")
    
    async def get_feedback_analytics(self, days: int = 30) -> Dict[str, Any]:
        """Get feedback analytics for the specified number of days"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT date, total_feedback, positive_feedback, negative_feedback,
                       average_rating, improvement_suggestions
                FROM feedback_analytics 
                WHERE date >= date('now', '-{} days')
                ORDER BY date DESC
            """.format(days))
            
            results = cursor.fetchall()
            conn.close()
            
            if not results:
                return {"message": "No feedback data available"}
            
            # Calculate summary statistics
            total_feedback = sum(r[1] for r in results)
            total_positive = sum(r[2] for r in results)
            total_negative = sum(r[3] for r in results)
            avg_rating = sum(r[4] for r in results) / len(results)
            total_improvements = sum(r[5] for r in results)
            
            return {
                "period_days": days,
                "total_feedback": total_feedback,
                "positive_feedback": total_positive,
                "negative_feedback": total_negative,
                "positive_ratio": total_positive / total_feedback if total_feedback > 0 else 0,
                "average_rating": round(avg_rating, 2),
                "improvement_suggestions": total_improvements,
                "daily_breakdown": [
                    {
                        "date": r[0],
                        "total": r[1],
                        "positive": r[2],
                        "negative": r[3],
                        "rating": r[4],
                        "improvements": r[5]
                    }
                    for r in results
                ]
            }
            
        except Exception as e:
            logger.error(f"Error getting feedback analytics: {e}")
            return {"error": str(e)}
    
    async def get_pending_reviews(self) -> List[Dict[str, Any]]:
        """Get responses that need human review"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Get responses with negative feedback that haven't been processed
            cursor.execute("""
                SELECT DISTINCT f.response_id, f.feedback_type, f.comment, f.timestamp
                FROM feedback f
                WHERE f.feedback_type IN ('thumbs_down', 'correction')
                AND f.processed = FALSE
                ORDER BY f.timestamp DESC
            """)
            
            results = cursor.fetchall()
            conn.close()
            
            pending_reviews = [
                {
                    "response_id": r[0],
                    "feedback_type": r[1],
                    "comment": r[2],
                    "timestamp": r[3]
                }
                for r in results
            ]
            
            return pending_reviews
            
        except Exception as e:
            logger.error(f"Error getting pending reviews: {e}")
            return []
    
    async def mark_feedback_processed(self, response_id: str):
        """Mark feedback as processed"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("""
                UPDATE feedback 
                SET processed = TRUE 
                WHERE response_id = ?
            """, (response_id,))
            
            conn.commit()
            conn.close()
            
            logger.info(f"Marked feedback as processed for response: {response_id}")
            
        except Exception as e:
            logger.error(f"Error marking feedback as processed: {e}")

class FeedbackLearningSystem:
    """
    System for learning from feedback to improve future responses
    """
    
    def __init__(self, feedback_manager: HumanFeedbackManager):
        self.feedback_manager = feedback_manager
        self.learning_patterns = {}
    
    async def analyze_feedback_patterns(self) -> Dict[str, Any]:
        """
        Analyze feedback patterns to identify common issues and improvements
        """
        try:
            # Get recent feedback data
            analytics = await self.feedback_manager.get_feedback_analytics(days=90)
            
            # Analyze patterns (simplified implementation)
            patterns = {
                "common_issues": await self._identify_common_issues(),
                "improvement_areas": await self._identify_improvement_areas(),
                "success_patterns": await self._identify_success_patterns(),
                "recommendations": await self._generate_recommendations()
            }
            
            return patterns
            
        except Exception as e:
            logger.error(f"Error analyzing feedback patterns: {e}")
            return {"error": str(e)}
    
    async def _identify_common_issues(self) -> List[str]:
        """Identify common issues from negative feedback"""
        # Simplified implementation - would use NLP in production
        return [
            "Incomplete step-by-step explanations",
            "Missing mathematical formulas",
            "Unclear calculation steps",
            "Incorrect final answers"
        ]
    
    async def _identify_improvement_areas(self) -> List[str]:
        """Identify areas for improvement"""
        return [
            "Better step-by-step breakdown",
            "More detailed explanations",
            "Include more examples",
            "Verify calculations"
        ]
    
    async def _identify_success_patterns(self) -> List[str]:
        """Identify patterns in successful responses"""
        return [
            "Clear step-by-step approach",
            "Visual aids and diagrams",
            "Multiple solution methods",
            "Real-world applications"
        ]
    
    async def _generate_recommendations(self) -> List[str]:
        """Generate recommendations for system improvement"""
        return [
            "Implement solution verification step",
            "Add visual representation for geometry problems",
            "Include alternative solution methods",
            "Enhance step-by-step explanations"
        ]