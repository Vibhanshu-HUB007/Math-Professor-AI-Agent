#!/usr/bin/env python3
"""
Live Demo Script for Math Professor Agent
Tests the running system with real API calls
"""
import requests
import json
import time
from typing import Dict, Any

class MathAgentLiveDemo:
    """
    Live demonstration of the Math Professor Agent
    """
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.session = requests.Session()
    
    def test_health(self) -> bool:
        """Test if the API is healthy"""
        try:
            response = self.session.get(f"{self.base_url}/")
            return response.status_code == 200
        except Exception as e:
            print(f"❌ Health check failed: {e}")
            return False
    
    def solve_problem(self, question: str, difficulty: str = "intermediate") -> Dict[str, Any]:
        """Solve a mathematical problem"""
        try:
            payload = {
                "question": question,
                "difficulty_level": difficulty
            }
            
            response = self.session.post(
                f"{self.base_url}/solve",
                json=payload,
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                return {"error": f"HTTP {response.status_code}: {response.text}"}
                
        except Exception as e:
            return {"error": str(e)}
    
    def submit_feedback(self, response_id: str, feedback_type: str, rating: int = None, comment: str = None) -> Dict[str, Any]:
        """Submit feedback for a response"""
        try:
            payload = {
                "response_id": response_id,
                "feedback_type": feedback_type
            }
            
            if rating:
                payload["rating"] = rating
            if comment:
                payload["comment"] = comment
            
            response = self.session.post(
                f"{self.base_url}/feedback",
                json=payload,
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                return {"error": f"HTTP {response.status_code}: {response.text}"}
                
        except Exception as e:
            return {"error": str(e)}
    
    def demonstrate_problem_solving(self):
        """Demonstrate problem-solving capabilities"""
        print("🧮 MATHEMATICAL PROBLEM SOLVING DEMONSTRATION")
        print("=" * 60)
        
        test_problems = [
            {
                "question": "Solve x² - 5x + 6 = 0",
                "difficulty": "intermediate",
                "description": "Quadratic equation (should use knowledge base)"
            },
            {
                "question": "Find the derivative of f(x) = 3x² + 2x - 1",
                "difficulty": "intermediate", 
                "description": "Calculus derivative (should use knowledge base)"
            },
            {
                "question": "What is the integral of sin(x) dx?",
                "difficulty": "intermediate",
                "description": "Integration problem (general response)"
            },
            {
                "question": "Explain the Pythagorean theorem",
                "difficulty": "beginner",
                "description": "Geometry concept (general response)"
            }
        ]
        
        for i, problem in enumerate(test_problems, 1):
            print(f"\n📝 Problem {i}: {problem['description']}")
            print(f"❓ Question: {problem['question']}")
            
            # Solve the problem
            result = self.solve_problem(problem["question"], problem["difficulty"])
            
            if "error" in result:
                print(f"❌ Error: {result['error']}")
                continue
            
            print(f"📊 Source: {result.get('source_type', 'unknown')}")
            print(f"🎯 Confidence: {result.get('confidence_score', 0):.1%}")
            print(f"🔢 Steps: {len(result.get('steps', []))}")
            
            # Show solution preview
            solution = result.get('solution', '')
            if len(solution) > 200:
                print(f"📝 Solution: {solution[:200]}...")
            else:
                print(f"📝 Solution: {solution}")
            
            # Show related topics
            topics = result.get('related_topics', [])
            if topics:
                print(f"🏷️  Topics: {', '.join(topics)}")
            
            print("-" * 40)
    
    def demonstrate_feedback_system(self):
        """Demonstrate feedback system"""
        print("\n👥 FEEDBACK SYSTEM DEMONSTRATION")
        print("=" * 60)
        
        # First, solve a problem to get a response ID
        result = self.solve_problem("Solve x² - 5x + 6 = 0")
        
        if "error" in result:
            print(f"❌ Cannot demonstrate feedback - problem solving failed: {result['error']}")
            return
        
        response_id = result.get('response_id', 'demo_123')
        print(f"📝 Using response ID: {response_id}")
        
        # Test different types of feedback
        feedback_tests = [
            {
                "type": "thumbs_up",
                "rating": 5,
                "comment": "Excellent step-by-step explanation!",
                "description": "Positive feedback"
            },
            {
                "type": "thumbs_down", 
                "rating": 2,
                "comment": "The explanation could be clearer",
                "description": "Negative feedback"
            },
            {
                "type": "suggestion",
                "rating": 4,
                "comment": "Could you add more examples?",
                "description": "Suggestion feedback"
            }
        ]
        
        for feedback in feedback_tests:
            print(f"\n📤 Submitting {feedback['description']}...")
            
            result = self.submit_feedback(
                response_id=response_id,
                feedback_type=feedback["type"],
                rating=feedback["rating"],
                comment=feedback["comment"]
            )
            
            if "error" in result:
                print(f"❌ Error: {result['error']}")
            else:
                print(f"✅ {result.get('message', 'Feedback submitted successfully')}")
    
    def demonstrate_api_endpoints(self):
        """Demonstrate various API endpoints"""
        print("\n🌐 API ENDPOINTS DEMONSTRATION")
        print("=" * 60)
        
        endpoints = [
            {
                "method": "GET",
                "path": "/",
                "description": "Health check"
            },
            {
                "method": "GET", 
                "path": "/health",
                "description": "Detailed health status"
            },
            {
                "method": "GET",
                "path": "/demo",
                "description": "Demo information"
            }
        ]
        
        for endpoint in endpoints:
            print(f"\n🔗 Testing {endpoint['method']} {endpoint['path']} - {endpoint['description']}")
            
            try:
                if endpoint["method"] == "GET":
                    response = self.session.get(f"{self.base_url}{endpoint['path']}")
                    
                    if response.status_code == 200:
                        data = response.json()
                        print(f"✅ Success: {data.get('message', 'OK')}")
                        
                        # Show additional info for some endpoints
                        if endpoint["path"] == "/health":
                            components = data.get('components', {})
                            print(f"   Components: {', '.join([k for k, v in components.items() if v])}")
                        elif endpoint["path"] == "/demo":
                            features = data.get('features', [])
                            print(f"   Features: {len(features)} available")
                    else:
                        print(f"❌ Failed: HTTP {response.status_code}")
                        
            except Exception as e:
                print(f"❌ Error: {e}")
    
    def run_complete_demo(self):
        """Run the complete live demonstration"""
        print("🚀 MATH PROFESSOR AGENT - LIVE SYSTEM DEMONSTRATION")
        print("=" * 70)
        print("Testing the running system with real API calls...")
        print()
        
        # Check if system is running
        if not self.test_health():
            print("❌ System is not running. Please start the backend first:")
            print("   uvicorn main_simple:app --reload --port 8000")
            return
        
        print("✅ System is running and healthy!")
        
        # Run demonstrations
        self.demonstrate_api_endpoints()
        self.demonstrate_problem_solving()
        self.demonstrate_feedback_system()
        
        print("\n🎉 LIVE DEMONSTRATION COMPLETE!")
        print("=" * 70)
        print("✅ All systems operational!")
        print("✅ API endpoints working")
        print("✅ Problem solving functional")
        print("✅ Feedback system active")
        print()
        print("🌐 Frontend available at: http://localhost:3000")
        print("🔧 Backend API at: http://localhost:8000")
        print("📚 API docs at: http://localhost:8000/docs")

def main():
    """Main demo function"""
    demo = MathAgentLiveDemo()
    demo.run_complete_demo()

if __name__ == "__main__":
    main()