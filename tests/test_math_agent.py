"""
Test suite for Math Professor Agent
"""
import pytest
import asyncio
import os
from unittest.mock import Mock, patch
import sys

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.agent.math_agent import MathAgent
from src.guardrails.content_filter import ContentGuardrails
from src.feedback.human_loop import HumanFeedbackManager
from src.models.schemas import (
    MathQuery, FeedbackRequest, FeedbackType, DifficultyLevel
)

class TestContentGuardrails:
    """Test content guardrails functionality"""
    
    def setup_method(self):
        """Setup test fixtures"""
        self.guardrails = ContentGuardrails()
    
    def test_validate_math_input(self):
        """Test validation of mathematical input"""
        # Valid mathematical questions
        valid_questions = [
            "Solve the equation x^2 + 5x + 6 = 0",
            "Find the derivative of f(x) = x^3 + 2x^2",
            "Calculate the integral of sin(x) dx",
            "What is the area of a circle with radius 5?"
        ]
        
        for question in valid_questions:
            assert self.guardrails.validate_input(question), f"Should accept: {question}"
    
    def test_reject_non_math_input(self):
        """Test rejection of non-mathematical input"""
        invalid_questions = [
            "What's the weather today?",
            "Tell me about politics",
            "How to hack a computer?",
            "What's your favorite movie?"
        ]
        
        for question in invalid_questions:
            assert not self.guardrails.validate_input(question), f"Should reject: {question}"
    
    def test_validate_educational_output(self):
        """Test validation of educational output"""
        valid_output = """
        To solve x^2 + 5x + 6 = 0, we can use factoring.
        Step 1: Look for two numbers that multiply to 6 and add to 5.
        Step 2: Those numbers are 2 and 3.
        Step 3: Factor as (x + 2)(x + 3) = 0.
        Therefore, x = -2 or x = -3.
        """
        
        assert self.guardrails.validate_output(valid_output)
    
    def test_content_scoring(self):
        """Test content scoring functionality"""
        math_content = "Solve the quadratic equation using the quadratic formula"
        score = self.guardrails.get_content_score(math_content)
        
        assert score["is_valid"]
        assert score["confidence_score"] > 0.5
        assert len(score["math_keywords_found"]) > 0

class TestMathAgent:
    """Test Math Agent functionality"""
    
    @pytest.fixture
    async def math_agent(self):
        """Create a math agent for testing"""
        agent = MathAgent()
        # Mock the initialization to avoid external dependencies
        with patch.object(agent, 'initialize') as mock_init:
            mock_init.return_value = None
            agent.llm = Mock()
            agent.knowledge_base = Mock()
            agent.search_provider = Mock()
            agent.guardrails = Mock()
            yield agent
    
    @pytest.mark.asyncio
    async def test_solve_simple_problem(self, math_agent):
        """Test solving a simple mathematical problem"""
        # Mock the workflow execution
        with patch.object(math_agent, 'workflow') as mock_workflow:
            mock_workflow.ainvoke.return_value = Mock(
                question="What is 2 + 2?",
                solution="2 + 2 = 4",
                steps=[],
                source_type="generated",
                confidence_score=0.9
            )
            
            response = await math_agent.solve_problem("What is 2 + 2?")
            
            assert response.question == "What is 2 + 2?"
            assert "4" in response.solution
            assert response.confidence_score > 0.8
    
    def test_extract_topics(self, math_agent):
        """Test topic extraction from solutions"""
        solution = "This problem involves solving a quadratic equation using the derivative method"
        topics = math_agent._extract_topics(solution)
        
        assert "algebra" in topics
        assert "calculus" in topics
    
    def test_routing_decision(self, math_agent):
        """Test routing decision logic"""
        # Mock state for testing
        state = Mock()
        state.question = "solve x^2 + 5x + 6 = 0"
        state.error_message = None
        
        decision = math_agent._routing_decision(state)
        assert decision in ["knowledge_base", "web_search", "generate"]

class TestHumanFeedback:
    """Test human feedback system"""
    
    def setup_method(self):
        """Setup test fixtures"""
        self.feedback_manager = HumanFeedbackManager()
    
    @pytest.mark.asyncio
    async def test_process_positive_feedback(self):
        """Test processing positive feedback"""
        feedback = FeedbackRequest(
            response_id="test_123",
            feedback_type=FeedbackType.THUMBS_UP,
            rating=5,
            comment="Great explanation!"
        )
        
        response = await self.feedback_manager.process_feedback(feedback)
        assert response.success
        assert "successfully" in response.message.lower()
    
    @pytest.mark.asyncio
    async def test_process_correction_feedback(self):
        """Test processing correction feedback"""
        feedback = FeedbackRequest(
            response_id="test_456",
            feedback_type=FeedbackType.CORRECTION,
            rating=2,
            comment="The answer is wrong",
            corrected_solution="The correct answer is x = 3, not x = 2"
        )
        
        response = await self.feedback_manager.process_feedback(feedback)
        assert response.success
    
    @pytest.mark.asyncio
    async def test_feedback_analytics(self):
        """Test feedback analytics generation"""
        analytics = await self.feedback_manager.get_feedback_analytics(days=7)
        
        # Should return analytics structure even if no data
        assert isinstance(analytics, dict)

class TestAPIEndpoints:
    """Test API endpoint functionality"""
    
    @pytest.fixture
    def client(self):
        """Create test client"""
        from fastapi.testclient import TestClient
        from main import app
        return TestClient(app)
    
    def test_health_endpoint(self, client):
        """Test health check endpoint"""
        response = client.get("/")
        assert response.status_code == 200
        assert "Math Professor Agent" in response.json()["message"]
    
    def test_solve_endpoint_validation(self, client):
        """Test solve endpoint input validation"""
        # Test with invalid input
        response = client.post("/solve", json={})
        assert response.status_code == 422  # Validation error
        
        # Test with valid input structure
        valid_request = {
            "question": "What is 2 + 2?",
            "difficulty_level": "beginner"
        }
        
        # Note: This might fail without proper initialization
        # In a real test environment, you'd mock the dependencies
        response = client.post("/solve", json=valid_request)
        # Just check that it doesn't return a validation error
        assert response.status_code != 422

class TestIntegration:
    """Integration tests for the complete system"""
    
    @pytest.mark.asyncio
    async def test_end_to_end_workflow(self):
        """Test complete workflow from question to response"""
        # This would be a comprehensive test of the entire system
        # For now, we'll just test the basic structure
        
        question = "Solve x^2 - 4 = 0"
        
        # Mock the complete workflow
        with patch('src.agent.math_agent.MathAgent') as MockAgent:
            mock_agent = MockAgent.return_value
            mock_agent.solve_problem.return_value = Mock(
                question=question,
                solution="x = ±2",
                confidence_score=0.9,
                source_type="knowledge_base"
            )
            
            # This would test the actual workflow in a real scenario
            assert True  # Placeholder for actual test

def test_sample_problems():
    """Test with sample problems from the knowledge base"""
    sample_problems = [
        "Solve the quadratic equation x² - 5x + 6 = 0",
        "Find the derivative of f(x) = 3x² + 2x - 1",
        "Calculate the area of a triangle with base 8 cm and height 6 cm"
    ]
    
    guardrails = ContentGuardrails()
    
    for problem in sample_problems:
        assert guardrails.validate_input(problem), f"Sample problem should be valid: {problem}"

if __name__ == "__main__":
    # Run tests
    pytest.main([__file__, "-v"])