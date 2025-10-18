"""
Content guardrails for input and output filtering
Ensures the system only handles mathematics-related content
"""
import re
import os
from typing import List, Dict, Any
import logging
from langchain_openai import OpenAI
from langchain_core.prompts import PromptTemplate

logger = logging.getLogger(__name__)

class ContentGuardrails:
    """
    AI Gateway guardrails for content filtering and validation
    """
    
    def __init__(self):
        self.allowed_topics = self._load_allowed_topics()
        self.blocked_patterns = self._load_blocked_patterns()
        self.math_keywords = self._load_math_keywords()
        
        # Initialize LLM for advanced content validation
        self.llm = OpenAI(
            temperature=0.0,
            max_tokens=100,
            openai_api_key=os.getenv("OPENAI_API_KEY")
        )
        
        self.validation_prompt = PromptTemplate(
            input_variables=["content"],
            template="""
            Analyze the following content and determine if it is related to mathematics education.
            
            Content: {content}
            
            Respond with only "MATH" if it's mathematics-related, or "NOT_MATH" if it's not.
            Mathematics includes: algebra, calculus, geometry, statistics, probability, number theory, 
            discrete math, linear algebra, differential equations, etc.
            
            Response:"""
        )
    
    def _load_allowed_topics(self) -> List[str]:
        """Load allowed mathematical topics"""
        topics = os.getenv("ALLOWED_TOPICS", "").split(",")
        default_topics = [
            "mathematics", "algebra", "calculus", "geometry", "statistics", 
            "probability", "trigonometry", "linear algebra", "differential equations",
            "number theory", "discrete mathematics", "mathematical analysis",
            "topology", "graph theory", "combinatorics", "optimization"
        ]
        return topics if topics[0] else default_topics
    
    def _load_blocked_patterns(self) -> List[str]:
        """Load patterns that should be blocked"""
        return [
            r"(?i)(hack|crack|exploit|malware|virus)",
            r"(?i)(personal|private|confidential|secret)",
            r"(?i)(violence|harm|illegal|criminal)",
            r"(?i)(adult|sexual|inappropriate)",
            r"(?i)(political|religious|controversial)"
        ]
    
    def _load_math_keywords(self) -> List[str]:
        """Load mathematical keywords for quick validation"""
        return [
            "equation", "formula", "solve", "calculate", "derivative", "integral",
            "function", "variable", "coefficient", "polynomial", "matrix",
            "vector", "theorem", "proof", "limit", "series", "sequence",
            "graph", "plot", "angle", "triangle", "circle", "square",
            "probability", "statistics", "mean", "median", "variance",
            "algebra", "geometry", "calculus", "trigonometry", "logarithm",
            "exponential", "factorial", "permutation", "combination"
        ]
    
    def validate_input(self, content: str) -> bool:
        """
        Validate input content using multiple layers of filtering
        
        Args:
            content: Input content to validate
            
        Returns:
            bool: True if content passes validation, False otherwise
        """
        try:
            # Layer 1: Basic pattern matching for blocked content
            if self._contains_blocked_patterns(content):
                logger.warning(f"Input blocked due to prohibited patterns: {content[:100]}...")
                return False
            
            # Layer 2: Mathematical keyword detection
            if self._contains_math_keywords(content):
                logger.info("Input validated via math keywords")
                return True
            
            # Layer 3: AI-based content classification
            if self._ai_content_validation(content):
                logger.info("Input validated via AI classification")
                return True
            
            logger.warning(f"Input rejected - not mathematics related: {content[:100]}...")
            return False
            
        except Exception as e:
            logger.error(f"Error in input validation: {e}")
            # Fail safe - reject on error
            return False
    
    def validate_output(self, content: str) -> bool:
        """
        Validate output content to ensure it's appropriate and educational
        
        Args:
            content: Output content to validate
            
        Returns:
            bool: True if content passes validation, False otherwise
        """
        try:
            # Check for blocked patterns
            if self._contains_blocked_patterns(content):
                logger.warning("Output blocked due to prohibited patterns")
                return False
            
            # Check for mathematical content
            if not (self._contains_math_keywords(content) or 
                   self._ai_content_validation(content)):
                logger.warning("Output rejected - not mathematics related")
                return False
            
            # Check for educational appropriateness
            if not self._is_educational_content(content):
                logger.warning("Output rejected - not educational")
                return False
            
            return True
            
        except Exception as e:
            logger.error(f"Error in output validation: {e}")
            # Fail safe - reject on error
            return False
    
    def _contains_blocked_patterns(self, content: str) -> bool:
        """Check if content contains any blocked patterns"""
        for pattern in self.blocked_patterns:
            if re.search(pattern, content):
                return True
        return False
    
    def _contains_math_keywords(self, content: str) -> bool:
        """Check if content contains mathematical keywords"""
        content_lower = content.lower()
        math_keyword_count = sum(1 for keyword in self.math_keywords 
                                if keyword in content_lower)
        
        # Require at least 2 math keywords for validation
        return math_keyword_count >= 2
    
    def _ai_content_validation(self, content: str) -> bool:
        """Use AI to validate if content is mathematics-related"""
        try:
            prompt = self.validation_prompt.format(content=content[:500])  # Limit content length
            response = self.llm(prompt).strip()
            return response == "MATH"
        except Exception as e:
            logger.error(f"AI validation failed: {e}")
            return False
    
    def _is_educational_content(self, content: str) -> bool:
        """Check if content is educational and appropriate"""
        educational_indicators = [
            "step", "solution", "explanation", "understand", "learn",
            "concept", "principle", "method", "approach", "technique",
            "example", "practice", "exercise", "problem", "answer"
        ]
        
        content_lower = content.lower()
        educational_count = sum(1 for indicator in educational_indicators 
                              if indicator in content_lower)
        
        return educational_count >= 2
    
    def get_content_score(self, content: str) -> Dict[str, Any]:
        """
        Get detailed content analysis score
        
        Args:
            content: Content to analyze
            
        Returns:
            Dict with analysis results
        """
        try:
            analysis = {
                "is_valid": False,
                "math_keywords_found": [],
                "educational_indicators": [],
                "blocked_patterns_found": [],
                "ai_classification": None,
                "confidence_score": 0.0
            }
            
            # Check math keywords
            content_lower = content.lower()
            analysis["math_keywords_found"] = [
                keyword for keyword in self.math_keywords 
                if keyword in content_lower
            ]
            
            # Check educational indicators
            educational_indicators = [
                "step", "solution", "explanation", "understand", "learn",
                "concept", "principle", "method", "approach", "technique"
            ]
            analysis["educational_indicators"] = [
                indicator for indicator in educational_indicators 
                if indicator in content_lower
            ]
            
            # Check blocked patterns
            for pattern in self.blocked_patterns:
                if re.search(pattern, content):
                    analysis["blocked_patterns_found"].append(pattern)
            
            # AI classification
            analysis["ai_classification"] = self._ai_content_validation(content)
            
            # Calculate confidence score
            math_score = min(len(analysis["math_keywords_found"]) / 3, 1.0)
            edu_score = min(len(analysis["educational_indicators"]) / 2, 1.0)
            ai_score = 1.0 if analysis["ai_classification"] else 0.0
            blocked_penalty = -1.0 if analysis["blocked_patterns_found"] else 0.0
            
            analysis["confidence_score"] = max(0.0, (math_score + edu_score + ai_score) / 3 + blocked_penalty)
            analysis["is_valid"] = (analysis["confidence_score"] > 0.5 and 
                                  not analysis["blocked_patterns_found"])
            
            return analysis
            
        except Exception as e:
            logger.error(f"Error in content scoring: {e}")
            return {"is_valid": False, "error": str(e)}