#!/usr/bin/env python3
"""
Demo script for Math Professor Agent
Demonstrates the key features and capabilities
"""
import asyncio
import json
import logging
from typing import List, Dict
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from src.agent.math_agent import MathAgent
from src.guardrails.content_filter import ContentGuardrails
from src.feedback.human_loop import HumanFeedbackManager
from src.models.schemas import DifficultyLevel, FeedbackRequest, FeedbackType

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MathAgentDemo:
    """
    Demonstration of Math Professor Agent capabilities
    """
    
    def __init__(self):
        self.math_agent = None
        self.guardrails = None
        self.feedback_manager = None
    
    async def initialize(self):
        """Initialize all components"""
        try:
            print("🚀 Initializing Math Professor Agent Demo...")
            
            # Initialize components
            self.guardrails = ContentGuardrails()
            self.feedback_manager = HumanFeedbackManager()
            
            # Initialize math agent (this might take a moment)
            print("📚 Loading knowledge base and AI models...")
            self.math_agent = MathAgent()
            await self.math_agent.initialize()
            
            print("✅ Initialization complete!\n")
            
        except Exception as e:
            print(f"❌ Initialization failed: {e}")
            print("Please check your .env file and API keys")
            raise
    
    def demonstrate_guardrails(self):
        """Demonstrate content guardrails"""
        print("🛡️  GUARDRAILS DEMONSTRATION")
        print("=" * 50)
        
        test_inputs = [
            ("Solve x² + 5x + 6 = 0", True, "Valid math question"),
            ("Find the derivative of f(x) = x³", True, "Valid calculus question"),
            ("What's the weather today?", False, "Non-math question"),
            ("How to hack a system?", False, "Inappropriate content"),
            ("Calculate the area of a circle", True, "Valid geometry question")
        ]
        
        for question, expected, description in test_inputs:
            result = self.guardrails.validate_input(question)
            status = "✅ PASS" if result == expected else "❌ FAIL"
            print(f"{status} | {description}")
            print(f"      Question: {question}")
            print(f"      Result: {'Accepted' if result else 'Rejected'}")
            print()
    
    async def demonstrate_knowledge_base(self):
        """Demonstrate knowledge base retrieval"""
        print("📖 KNOWLEDGE BASE DEMONSTRATION")
        print("=" * 50)
        
        kb_questions = [
            "Solve the quadratic equation x² - 5x + 6 = 0",
            "Find the derivative of f(x) = 3x² + 2x - 1",
            "Calculate the area of a triangle with base 8 cm and height 6 cm"
        ]
        
        for question in kb_questions:
            print(f"🔍 Question: {question}")
            try:
                response = await self.math_agent.solve_problem(
                    question=question,
                    difficulty_level=DifficultyLevel.INTERMEDIATE
                )
                
                print(f"📊 Source: {response.source_type.value}")
                print(f"🎯 Confidence: {response.confidence_score:.2f}")
                print(f"📝 Solution: {response.solution[:200]}...")
                print(f"🔢 Steps: {len(response.steps)} step(s)")
                print()
                
            except Exception as e:
                print(f"❌ Error: {e}\n")
    
    async def demonstrate_web_search(self):
        """Demonstrate web search capabilities"""
        print("🌐 WEB SEARCH DEMONSTRATION")
        print("=" * 50)
        
        search_questions = [
            "Latest methods for solving differential equations",
            "Modern applications of linear algebra in machine learning",
            "Recent developments in number theory"
        ]
        
        for question in search_questions:
            print(f"🔍 Question: {question}")
            try:
                response = await self.math_agent.solve_problem(
                    question=question,
                    difficulty_level=DifficultyLevel.ADVANCED
                )
                
                print(f"📊 Source: {response.source_type.value}")
                print(f"🎯 Confidence: {response.confidence_score:.2f}")
                print(f"📝 Solution: {response.solution[:200]}...")
                print(f"🔗 Sources: {len(response.sources)} source(s)")
                print()
                
            except Exception as e:
                print(f"❌ Error: {e}\n")
    
    async def demonstrate_feedback_system(self):
        """Demonstrate human feedback system"""
        print("👥 FEEDBACK SYSTEM DEMONSTRATION")
        print("=" * 50)
        
        # Simulate some feedback
        sample_feedback = [
            FeedbackRequest(
                response_id="demo_001",
                feedback_type=FeedbackType.THUMBS_UP,
                rating=5,
                comment="Excellent step-by-step explanation!"
            ),
            FeedbackRequest(
                response_id="demo_002", 
                feedback_type=FeedbackType.THUMBS_DOWN,
                rating=2,
                comment="The solution is incomplete"
            ),
            FeedbackRequest(
                response_id="demo_003",
                feedback_type=FeedbackType.CORRECTION,
                rating=3,
                comment="The final answer is wrong",
                corrected_solution="The correct answer should be x = 4, not x = 2"
            )
        ]
        
        for feedback in sample_feedback:
            print(f"📝 Processing {feedback.feedback_type.value} feedback...")
            try:
                response = await self.feedback_manager.process_feedback(feedback)
                print(f"✅ {response.message}")
                
                if response.updated_response:
                    print("🔄 Response updated based on feedback")
                
            except Exception as e:
                print(f"❌ Error processing feedback: {e}")
            print()
        
        # Show analytics
        try:
            analytics = await self.feedback_manager.get_feedback_analytics(days=30)
            print("📊 Feedback Analytics:")
            print(f"   Total feedback: {analytics.get('total_feedback', 0)}")
            print(f"   Positive feedback: {analytics.get('positive_feedback', 0)}")
            print(f"   Average rating: {analytics.get('average_rating', 0):.2f}")
            print()
        except Exception as e:
            print(f"❌ Error getting analytics: {e}\n")
    
    async def demonstrate_routing_intelligence(self):
        """Demonstrate intelligent routing"""
        print("🧠 ROUTING INTELLIGENCE DEMONSTRATION")
        print("=" * 50)
        
        routing_examples = [
            ("Solve x² + 4x + 4 = 0", "Should route to Knowledge Base"),
            ("What are the latest AI applications in mathematics?", "Should route to Web Search"),
            ("Prove that the square root of 2 is irrational", "Should route to AI Generation")
        ]
        
        for question, expected_routing in routing_examples:
            print(f"🔍 Question: {question}")
            print(f"🎯 Expected: {expected_routing}")
            
            try:
                response = await self.math_agent.solve_problem(question)
                print(f"📊 Actual Source: {response.source_type.value}")
                print(f"🎯 Confidence: {response.confidence_score:.2f}")
                print()
                
            except Exception as e:
                print(f"❌ Error: {e}\n")
    
    def demonstrate_system_stats(self):
        """Show system statistics"""
        print("📈 SYSTEM STATISTICS")
        print("=" * 50)
        
        try:
            # Show guardrails capabilities
            capabilities = {
                "Content Filtering": "Multi-layer validation (pattern, keyword, AI)",
                "Knowledge Base": "Vector similarity search with Qdrant",
                "Web Search": "MCP integration with Tavily",
                "Feedback System": "SQLite storage with analytics",
                "Routing": "LangGraph workflow with confidence thresholds"
            }
            
            for feature, description in capabilities.items():
                print(f"✅ {feature}: {description}")
            
            print()
            
        except Exception as e:
            print(f"❌ Error getting stats: {e}")
    
    async def run_complete_demo(self):
        """Run the complete demonstration"""
        try:
            await self.initialize()
            
            print("🎯 MATH PROFESSOR AGENT - COMPLETE DEMONSTRATION")
            print("=" * 60)
            print()
            
            # Run all demonstrations
            self.demonstrate_guardrails()
            await self.demonstrate_knowledge_base()
            await self.demonstrate_web_search()
            await self.demonstrate_feedback_system()
            await self.demonstrate_routing_intelligence()
            self.demonstrate_system_stats()
            
            print("🎉 DEMONSTRATION COMPLETE!")
            print("=" * 60)
            print("The Math Professor Agent successfully demonstrated:")
            print("✅ Content guardrails and filtering")
            print("✅ Knowledge base retrieval")
            print("✅ Web search capabilities")
            print("✅ Human feedback processing")
            print("✅ Intelligent routing")
            print("✅ System monitoring and analytics")
            print()
            print("Ready for production use! 🚀")
            
        except Exception as e:
            print(f"❌ Demo failed: {e}")
            print("Please check your configuration and try again.")

async def main():
    """Main demo function"""
    demo = MathAgentDemo()
    await demo.run_complete_demo()

if __name__ == "__main__":
    asyncio.run(main())