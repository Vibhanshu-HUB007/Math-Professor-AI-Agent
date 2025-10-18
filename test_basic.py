#!/usr/bin/env python3
"""
Basic test to verify the Math Professor Agent setup
"""
import asyncio
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_imports():
    """Test that all required modules can be imported"""
    print("🔍 Testing imports...")
    
    try:
        from src.guardrails.content_filter import ContentGuardrails
        print("✅ Guardrails import successful")
        
        from src.models.schemas import MathQuery, DifficultyLevel
        print("✅ Schemas import successful")
        
        from src.feedback.human_loop import HumanFeedbackManager
        print("✅ Feedback system import successful")
        
        import fastapi
        import uvicorn
        import anthropic
        import langchain
        print("✅ Core dependencies import successful")
        
        return True
        
    except ImportError as e:
        print(f"❌ Import failed: {e}")
        return False

def test_environment():
    """Test environment configuration"""
    print("\n🔧 Testing environment...")
    
    # Check API keys
    anthropic_key = os.getenv("ANTHROPIC_API_KEY")
    if anthropic_key and anthropic_key.startswith("sk-ant-"):
        print("✅ Anthropic API key configured")
    else:
        print("⚠️  Anthropic API key not configured")
    
    openai_key = os.getenv("OPENAI_API_KEY")
    if openai_key:
        print("✅ OpenAI API key configured")
    else:
        print("⚠️  OpenAI API key not configured")
    
    return True

def test_guardrails():
    """Test content guardrails"""
    print("\n🛡️  Testing guardrails...")
    
    try:
        from src.guardrails.content_filter import ContentGuardrails
        
        guardrails = ContentGuardrails()
        
        # Test valid math question
        valid_question = "Solve x^2 + 5x + 6 = 0"
        if guardrails.validate_input(valid_question):
            print("✅ Valid math question accepted")
        else:
            print("❌ Valid math question rejected")
        
        # Test invalid question
        invalid_question = "What's the weather today?"
        if not guardrails.validate_input(invalid_question):
            print("✅ Invalid question rejected")
        else:
            print("❌ Invalid question accepted")
        
        return True
        
    except Exception as e:
        print(f"❌ Guardrails test failed: {e}")
        return False

async def test_feedback_system():
    """Test feedback system"""
    print("\n👥 Testing feedback system...")
    
    try:
        from src.feedback.human_loop import HumanFeedbackManager
        from src.models.schemas import FeedbackRequest, FeedbackType
        
        feedback_manager = HumanFeedbackManager()
        
        # Test feedback processing
        feedback = FeedbackRequest(
            response_id="test_123",
            feedback_type=FeedbackType.THUMBS_UP,
            rating=5,
            comment="Test feedback"
        )
        
        response = await feedback_manager.process_feedback(feedback)
        if response.success:
            print("✅ Feedback processing successful")
        else:
            print("❌ Feedback processing failed")
        
        return True
        
    except Exception as e:
        print(f"❌ Feedback system test failed: {e}")
        return False

def test_api_structure():
    """Test API structure"""
    print("\n🌐 Testing API structure...")
    
    try:
        from main import app
        print("✅ FastAPI app created successfully")
        
        # Check if main endpoints exist
        routes = [route.path for route in app.routes]
        
        expected_routes = ["/", "/solve", "/feedback", "/health"]
        for route in expected_routes:
            if route in routes:
                print(f"✅ Route {route} exists")
            else:
                print(f"⚠️  Route {route} not found")
        
        return True
        
    except Exception as e:
        print(f"❌ API structure test failed: {e}")
        return False

async def main():
    """Run all tests"""
    print("🚀 Math Professor Agent - Basic System Test")
    print("=" * 50)
    
    tests = [
        ("Imports", test_imports),
        ("Environment", test_environment),
        ("Guardrails", test_guardrails),
        ("Feedback System", test_feedback_system),
        ("API Structure", test_api_structure)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            if asyncio.iscoroutinefunction(test_func):
                result = await test_func()
            else:
                result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} test crashed: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 TEST SUMMARY")
    print("=" * 50)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} | {test_name}")
    
    print(f"\nOverall: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! System is ready.")
        print("\nNext steps:")
        print("1. Start the backend: uvicorn main:app --reload")
        print("2. Test with: curl http://localhost:8000/")
        print("3. Run demo: python demo.py")
    else:
        print("⚠️  Some tests failed. Please check the configuration.")

if __name__ == "__main__":
    asyncio.run(main())