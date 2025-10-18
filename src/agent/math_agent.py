"""
Main Math Agent with routing logic using LangGraph
"""
import os
import uuid
import logging
from typing import Dict, Any, List, Optional
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langgraph.graph import StateGraph, END

from src.models.schemas import (
    AgentState, MathResponse, SolutionStep, 
    SourceType, DifficultyLevel
)
from src.knowledge_base.vector_store import MathKnowledgeBase
from src.search.mcp_search import MCPSearchProvider
from src.guardrails.content_filter import ContentGuardrails

logger = logging.getLogger(__name__)

class MathAgent:
    """
    Main mathematical problem-solving agent with routing capabilities
    """
    
    def __init__(self):
        self.llm = None
        self.knowledge_base = None
        self.search_provider = None
        self.guardrails = None
        self.workflow = None
        
        # Confidence thresholds for routing decisions
        self.kb_confidence_threshold = 0.7
        self.search_confidence_threshold = 0.6
        self.human_review_threshold = 0.5
    
    async def initialize(self):
        """Initialize the math agent and all its components"""
        try:
            # Initialize LLM
            self.llm = ChatOpenAI(
                model="gpt-4",
                temperature=float(os.getenv("TEMPERATURE", 0.1)),
                max_tokens=int(os.getenv("MAX_TOKENS", 2000)),
                openai_api_key=os.getenv("OPENAI_API_KEY")
            )
            
            # Initialize components
            self.knowledge_base = MathKnowledgeBase()
            await self.knowledge_base.initialize()
            
            self.search_provider = MCPSearchProvider()
            self.guardrails = ContentGuardrails()
            
            # Build the workflow graph
            self._build_workflow()
            
            logger.info("Math Agent initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize Math Agent: {e}")
            raise
    
    def _build_workflow(self):
        """Build the LangGraph workflow for problem solving"""
        
        # Define the workflow graph
        workflow = StateGraph(AgentState)
        
        # Add nodes
        workflow.add_node("route_query", self._route_query)
        workflow.add_node("search_knowledge_base", self._search_knowledge_base)
        workflow.add_node("web_search", self._web_search)
        workflow.add_node("generate_solution", self._generate_solution)
        workflow.add_node("validate_solution", self._validate_solution)
        workflow.add_node("human_review", self._human_review)
        
        # Set entry point
        workflow.set_entry_point("route_query")
        
        # Add conditional edges
        workflow.add_conditional_edges(
            "route_query",
            self._routing_decision,
            {
                "knowledge_base": "search_knowledge_base",
                "web_search": "web_search",
                "generate": "generate_solution"
            }
        )
        
        workflow.add_conditional_edges(
            "search_knowledge_base",
            self._kb_result_decision,
            {
                "found": "generate_solution",
                "not_found": "web_search",
                "insufficient": "web_search"
            }
        )
        
        workflow.add_conditional_edges(
            "web_search",
            self._search_result_decision,
            {
                "found": "generate_solution",
                "not_found": "generate_solution"
            }
        )
        
        workflow.add_edge("generate_solution", "validate_solution")
        
        workflow.add_conditional_edges(
            "validate_solution",
            self._validation_decision,
            {
                "approved": END,
                "needs_review": "human_review",
                "retry": "generate_solution"
            }
        )
        
        workflow.add_edge("human_review", END)
        
        # Compile the workflow
        self.workflow = workflow.compile()
    
    async def solve_problem(self, question: str, context: Optional[str] = None, 
                          difficulty_level: DifficultyLevel = DifficultyLevel.INTERMEDIATE) -> MathResponse:
        """
        Solve a mathematical problem using the agentic workflow
        """
        try:
            # Initialize state
            initial_state = AgentState(
                question=question,
                context=context,
                difficulty_level=difficulty_level
            )
            
            # Execute the workflow
            final_state = await self.workflow.ainvoke(initial_state)
            
            # Build response
            response = MathResponse(
                question=final_state.question,
                solution=final_state.solution or "Unable to generate solution",
                steps=final_state.steps,
                source_type=final_state.source_type or SourceType.GENERATED,
                confidence_score=final_state.confidence_score,
                sources=[],  # Will be populated based on source_type
                related_topics=self._extract_topics(final_state.solution or ""),
                difficulty_level=final_state.difficulty_level,
                response_id=str(uuid.uuid4())
            )
            
            # Add sources based on source type
            if final_state.source_type == SourceType.KNOWLEDGE_BASE and final_state.kb_results:
                response.sources = [f"KB Entry: {entry.id}" for entry in final_state.kb_results[:3]]
            elif final_state.source_type == SourceType.WEB_SEARCH and final_state.search_results:
                response.sources = [result.url for result in final_state.search_results[:3]]
            
            return response
            
        except Exception as e:
            logger.error(f"Error solving problem: {e}")
            # Return error response
            return MathResponse(
                question=question,
                solution=f"Error occurred while solving the problem: {str(e)}",
                steps=[],
                source_type=SourceType.GENERATED,
                confidence_score=0.0,
                sources=[],
                related_topics=[],
                difficulty_level=difficulty_level,
                response_id=str(uuid.uuid4())
            )
    
    async def _route_query(self, state: AgentState) -> AgentState:
        """Route the query based on initial analysis"""
        try:
            # Analyze the question to determine routing strategy
            analysis_prompt = ChatPromptTemplate.from_template("""
            Analyze this mathematical question and determine the best approach:
            
            Question: {question}
            Context: {context}
            
            Consider:
            1. Is this a standard mathematical problem that might be in a knowledge base?
            2. Does it require current information or web search?
            3. Is it complex enough to need step-by-step generation?
            
            Respond with one of: "knowledge_base", "web_search", or "generate"
            Also provide a confidence score (0-1) for your decision.
            
            Format: DECISION|CONFIDENCE
            """)
            
            response = await self.llm.ainvoke(
                analysis_prompt.format_messages(
                    question=state.question,
                    context=state.context or "None"
                )
            )
            
            decision_text = response.content.strip()
            parts = decision_text.split("|")
            
            if len(parts) >= 2:
                decision = parts[0].strip().lower()
                confidence = float(parts[1].strip())
            else:
                decision = "knowledge_base"  # Default
                confidence = 0.5
            
            state.confidence_score = confidence
            logger.info(f"Routing decision: {decision} (confidence: {confidence})")
            
            return state
            
        except Exception as e:
            logger.error(f"Error in query routing: {e}")
            state.error_message = str(e)
            return state
    
    async def _search_knowledge_base(self, state: AgentState) -> AgentState:
        """Search the knowledge base for similar problems"""
        try:
            results = await self.knowledge_base.search_similar(
                query=state.question,
                limit=5,
                score_threshold=self.kb_confidence_threshold
            )
            
            state.kb_results = results
            logger.info(f"Found {len(results)} KB results")
            
            return state
            
        except Exception as e:
            logger.error(f"Error searching knowledge base: {e}")
            state.error_message = str(e)
            return state
    
    async def _web_search(self, state: AgentState) -> AgentState:
        """Perform web search for the problem"""
        try:
            results = await self.search_provider.search_math_content(
                query=state.question,
                max_results=5
            )
            
            state.search_results = results
            logger.info(f"Found {len(results)} web search results")
            
            return state
            
        except Exception as e:
            logger.error(f"Error in web search: {e}")
            state.error_message = str(e)
            return state
    
    async def _generate_solution(self, state: AgentState) -> AgentState:
        """Generate a step-by-step solution"""
        try:
            # Prepare context from KB or search results
            context_info = ""
            
            if state.kb_results:
                context_info = "Knowledge Base Results:\n"
                for i, entry in enumerate(state.kb_results[:2], 1):
                    context_info += f"{i}. {entry.question}\n   Solution: {entry.solution[:200]}...\n\n"
                state.source_type = SourceType.KNOWLEDGE_BASE
            
            elif state.search_results:
                context_info = "Web Search Results:\n"
                for i, result in enumerate(state.search_results[:2], 1):
                    context_info += f"{i}. {result.title}\n   Content: {result.content[:200]}...\n\n"
                state.source_type = SourceType.WEB_SEARCH
            
            else:
                state.source_type = SourceType.GENERATED
            
            # Generate solution
            solution_prompt = ChatPromptTemplate.from_template("""
            You are a mathematics professor. Solve this problem step by step in a clear, educational manner.
            
            Question: {question}
            Context: {context}
            Difficulty Level: {difficulty_level}
            
            Reference Information:
            {context_info}
            
            Provide:
            1. A complete solution explanation
            2. Step-by-step breakdown with clear reasoning
            3. Mathematical formulas where applicable
            4. Final answer
            
            Make it educational and easy to understand for students.
            """)
            
            response = await self.llm.ainvoke(
                solution_prompt.format_messages(
                    question=state.question,
                    context=state.context or "None",
                    difficulty_level=state.difficulty_level.value,
                    context_info=context_info
                )
            )
            
            state.solution = response.content
            
            # Extract steps (simplified - could be enhanced)
            state.steps = self._extract_solution_steps(response.content)
            
            # Calculate confidence based on available information
            if state.kb_results:
                state.confidence_score = 0.9
            elif state.search_results:
                state.confidence_score = 0.7
            else:
                state.confidence_score = 0.6
            
            logger.info("Generated solution successfully")
            return state
            
        except Exception as e:
            logger.error(f"Error generating solution: {e}")
            state.error_message = str(e)
            return state
    
    async def _validate_solution(self, state: AgentState) -> AgentState:
        """Validate the generated solution"""
        try:
            if not state.solution:
                state.needs_human_review = True
                return state
            
            # Use guardrails to validate output
            is_valid = self.guardrails.validate_output(state.solution)
            
            if not is_valid:
                state.needs_human_review = True
                logger.warning("Solution failed guardrails validation")
            
            # Check confidence threshold
            if state.confidence_score < self.human_review_threshold:
                state.needs_human_review = True
                logger.info(f"Solution needs human review (confidence: {state.confidence_score})")
            
            return state
            
        except Exception as e:
            logger.error(f"Error validating solution: {e}")
            state.error_message = str(e)
            state.needs_human_review = True
            return state
    
    async def _human_review(self, state: AgentState) -> AgentState:
        """Mark solution for human review"""
        state.needs_human_review = True
        logger.info("Solution marked for human review")
        return state
    
    def _routing_decision(self, state: AgentState) -> str:
        """Decide routing based on state analysis"""
        if state.error_message:
            return "generate"
        
        # Simple routing logic - could be enhanced
        question_lower = state.question.lower()
        
        # Check for standard problem patterns
        standard_patterns = ["solve", "find", "calculate", "derivative", "integral", "equation"]
        if any(pattern in question_lower for pattern in standard_patterns):
            return "knowledge_base"
        
        # Check for current/specific information needs
        current_patterns = ["latest", "recent", "current", "new", "today"]
        if any(pattern in question_lower for pattern in current_patterns):
            return "web_search"
        
        return "knowledge_base"  # Default to KB first
    
    def _kb_result_decision(self, state: AgentState) -> str:
        """Decide based on KB search results"""
        if not state.kb_results:
            return "not_found"
        
        # Check if we have high-quality results
        high_quality_results = [r for r in state.kb_results if len(r.solution) > 100]
        
        if len(high_quality_results) >= 1:
            return "found"
        elif len(state.kb_results) > 0:
            return "insufficient"
        else:
            return "not_found"
    
    def _search_result_decision(self, state: AgentState) -> str:
        """Decide based on web search results"""
        if state.search_results and len(state.search_results) > 0:
            return "found"
        return "not_found"
    
    def _validation_decision(self, state: AgentState) -> str:
        """Decide based on solution validation"""
        if state.error_message:
            return "retry"
        
        if state.needs_human_review:
            return "needs_review"
        
        return "approved"
    
    def _extract_solution_steps(self, solution: str) -> List[SolutionStep]:
        """Extract solution steps from the generated text"""
        steps = []
        
        # Simple step extraction - could be enhanced with better parsing
        lines = solution.split('\n')
        step_number = 1
        
        for line in lines:
            line = line.strip()
            if line and (line.startswith(f"{step_number}.") or 
                        line.startswith(f"Step {step_number}") or
                        "step" in line.lower()):
                
                step = SolutionStep(
                    step_number=step_number,
                    description=line,
                    formula=None,
                    calculation=None,
                    result=None
                )
                steps.append(step)
                step_number += 1
        
        # If no explicit steps found, create a single step
        if not steps:
            steps.append(SolutionStep(
                step_number=1,
                description="Complete solution",
                formula=None,
                calculation=None,
                result=solution[:200] + "..." if len(solution) > 200 else solution
            ))
        
        return steps
    
    def _extract_topics(self, solution: str) -> List[str]:
        """Extract mathematical topics from the solution"""
        topic_keywords = {
            "algebra": ["equation", "variable", "solve", "polynomial"],
            "calculus": ["derivative", "integral", "limit", "function"],
            "geometry": ["triangle", "circle", "angle", "area", "volume"],
            "statistics": ["probability", "mean", "median", "variance"],
            "trigonometry": ["sin", "cos", "tan", "angle"],
            "linear_algebra": ["matrix", "vector", "determinant"]
        }
        
        solution_lower = solution.lower()
        found_topics = []
        
        for topic, keywords in topic_keywords.items():
            if any(keyword in solution_lower for keyword in keywords):
                found_topics.append(topic)
        
        return found_topics
    
    async def get_knowledge_base_stats(self) -> Dict[str, Any]:
        """Get knowledge base statistics"""
        if self.knowledge_base:
            return await self.knowledge_base.get_stats()
        return {"error": "Knowledge base not initialized"}
    
    async def check_knowledge_base_health(self) -> bool:
        """Check knowledge base health"""
        if self.knowledge_base:
            return await self.knowledge_base.health_check()
        return False