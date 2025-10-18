"""
JEE Benchmark evaluation script for the Math Agent
"""
import asyncio
import json
import time
import logging
from typing import List, Dict, Any
from pathlib import Path
import pandas as pd
import sys
import os

# Add parent directory to path to import our modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.agent.math_agent import MathAgent
from src.models.schemas import DifficultyLevel

logger = logging.getLogger(__name__)

class JEEBenchmark:
    """
    JEE benchmark evaluation for the Math Agent
    """
    
    def __init__(self):
        self.math_agent = None
        self.benchmark_data = []
        self.results = []
    
    async def initialize(self):
        """Initialize the math agent for benchmarking"""
        try:
            self.math_agent = MathAgent()
            await self.math_agent.initialize()
            logger.info("Math Agent initialized for benchmarking")
        except Exception as e:
            logger.error(f"Failed to initialize Math Agent: {e}")
            raise
    
    def load_jee_dataset(self) -> List[Dict[str, Any]]:
        """
        Load JEE benchmark dataset
        In a real implementation, this would load from a proper JEE dataset
        """
        # Sample JEE-level problems for demonstration
        jee_problems = [
            {
                "id": "jee_001",
                "question": "Find the number of solutions of the equation sin(x) = x/10 in the interval [-10π, 10π]",
                "subject": "mathematics",
                "topic": "trigonometry",
                "difficulty": "jee",
                "expected_answer": "21 solutions",
                "solution_type": "numerical"
            },
            {
                "id": "jee_002", 
                "question": "If f(x) = x³ - 6x² + 11x - 6, find all the roots of f(x) = 0",
                "subject": "mathematics",
                "topic": "algebra",
                "difficulty": "jee",
                "expected_answer": "x = 1, 2, 3",
                "solution_type": "algebraic"
            },
            {
                "id": "jee_003",
                "question": "Find the area bounded by the curves y = x² and y = 2x - x²",
                "subject": "mathematics", 
                "topic": "calculus",
                "difficulty": "jee",
                "expected_answer": "4/3 square units",
                "solution_type": "integration"
            },
            {
                "id": "jee_004",
                "question": "In how many ways can 5 boys and 3 girls be arranged in a row such that no two girls are together?",
                "subject": "mathematics",
                "topic": "combinatorics", 
                "difficulty": "jee",
                "expected_answer": "14400 ways",
                "solution_type": "combinatorial"
            },
            {
                "id": "jee_005",
                "question": "Find the equation of the tangent to the circle x² + y² = 25 at the point (3, 4)",
                "subject": "mathematics",
                "topic": "coordinate_geometry",
                "difficulty": "jee", 
                "expected_answer": "3x + 4y = 25",
                "solution_type": "geometric"
            },
            {
                "id": "jee_006",
                "question": "Solve the differential equation dy/dx + y = e^(-x)",
                "subject": "mathematics",
                "topic": "differential_equations",
                "difficulty": "jee",
                "expected_answer": "y = xe^(-x) + Ce^(-x)",
                "solution_type": "differential"
            },
            {
                "id": "jee_007",
                "question": "Find the sum of the series 1 + 2x + 3x² + 4x³ + ... for |x| < 1",
                "subject": "mathematics",
                "topic": "series",
                "difficulty": "jee",
                "expected_answer": "1/(1-x)²",
                "solution_type": "series"
            },
            {
                "id": "jee_008",
                "question": "If A = [[1, 2], [3, 4]], find A^(-1) and verify that AA^(-1) = I",
                "subject": "mathematics",
                "topic": "matrices",
                "difficulty": "jee",
                "expected_answer": "A^(-1) = [[-2, 1], [3/2, -1/2]]",
                "solution_type": "matrix"
            },
            {
                "id": "jee_009",
                "question": "Find the probability that a randomly selected 3-digit number is divisible by 7",
                "subject": "mathematics",
                "topic": "probability",
                "difficulty": "jee",
                "expected_answer": "128/900 = 32/225",
                "solution_type": "probability"
            },
            {
                "id": "jee_010",
                "question": "Find the maximum value of f(x) = x³ - 3x² + 2 on the interval [0, 3]",
                "subject": "mathematics",
                "topic": "optimization",
                "difficulty": "jee",
                "expected_answer": "Maximum value is 2 at x = 3",
                "solution_type": "optimization"
            }
        ]
        
        self.benchmark_data = jee_problems
        logger.info(f"Loaded {len(jee_problems)} JEE benchmark problems")
        return jee_problems
    
    async def evaluate_single_problem(self, problem: Dict[str, Any]) -> Dict[str, Any]:
        """
        Evaluate a single JEE problem
        """
        try:
            start_time = time.time()
            
            # Solve the problem using the math agent
            response = await self.math_agent.solve_problem(
                question=problem["question"],
                difficulty_level=DifficultyLevel.JEE
            )
            
            end_time = time.time()
            solve_time = end_time - start_time
            
            # Evaluate the response
            evaluation = self._evaluate_response(problem, response)
            
            result = {
                "problem_id": problem["id"],
                "question": problem["question"],
                "topic": problem["topic"],
                "expected_answer": problem["expected_answer"],
                "agent_solution": response.solution,
                "agent_steps": len(response.steps),
                "source_type": response.source_type.value,
                "confidence_score": response.confidence_score,
                "solve_time_seconds": solve_time,
                "evaluation": evaluation
            }
            
            logger.info(f"Evaluated problem {problem['id']}: {evaluation['overall_score']:.2f}")
            return result
            
        except Exception as e:
            logger.error(f"Error evaluating problem {problem['id']}: {e}")
            return {
                "problem_id": problem["id"],
                "question": problem["question"],
                "topic": problem["topic"],
                "expected_answer": problem["expected_answer"],
                "agent_solution": f"Error: {str(e)}",
                "agent_steps": 0,
                "source_type": "error",
                "confidence_score": 0.0,
                "solve_time_seconds": 0.0,
                "evaluation": {
                    "correctness_score": 0.0,
                    "completeness_score": 0.0,
                    "clarity_score": 0.0,
                    "overall_score": 0.0,
                    "error": str(e)
                }
            }
    
    def _evaluate_response(self, problem: Dict[str, Any], response) -> Dict[str, Any]:
        """
        Evaluate the agent's response against the expected answer
        This is a simplified evaluation - in practice, you'd use more sophisticated methods
        """
        try:
            solution = response.solution.lower()
            expected = problem["expected_answer"].lower()
            
            # Correctness evaluation (simplified)
            correctness_score = 0.0
            if any(word in solution for word in expected.split()):
                correctness_score = 0.7  # Partial credit for containing expected elements
            
            # Check for mathematical accuracy indicators
            if "=" in solution and "=" in expected:
                correctness_score = max(correctness_score, 0.8)
            
            # Completeness evaluation
            completeness_score = 0.0
            if len(response.steps) > 0:
                completeness_score += 0.3
            if len(solution) > 100:  # Detailed explanation
                completeness_score += 0.4
            if response.confidence_score > 0.7:
                completeness_score += 0.3
            
            # Clarity evaluation
            clarity_score = 0.0
            clarity_indicators = ["step", "therefore", "thus", "because", "since"]
            clarity_count = sum(1 for indicator in clarity_indicators if indicator in solution)
            clarity_score = min(clarity_count / 3, 1.0)
            
            # Overall score
            overall_score = (correctness_score * 0.5 + 
                           completeness_score * 0.3 + 
                           clarity_score * 0.2)
            
            return {
                "correctness_score": correctness_score,
                "completeness_score": completeness_score,
                "clarity_score": clarity_score,
                "overall_score": overall_score,
                "has_steps": len(response.steps) > 0,
                "solution_length": len(solution),
                "confidence": response.confidence_score
            }
            
        except Exception as e:
            logger.error(f"Error in response evaluation: {e}")
            return {
                "correctness_score": 0.0,
                "completeness_score": 0.0,
                "clarity_score": 0.0,
                "overall_score": 0.0,
                "error": str(e)
            }
    
    async def run_benchmark(self) -> Dict[str, Any]:
        """
        Run the complete JEE benchmark
        """
        try:
            logger.info("Starting JEE benchmark evaluation...")
            
            # Load benchmark data
            problems = self.load_jee_dataset()
            
            # Evaluate each problem
            results = []
            for i, problem in enumerate(problems, 1):
                logger.info(f"Evaluating problem {i}/{len(problems)}: {problem['id']}")
                result = await self.evaluate_single_problem(problem)
                results.append(result)
                
                # Add small delay to avoid overwhelming the system
                await asyncio.sleep(1)
            
            self.results = results
            
            # Calculate overall statistics
            stats = self._calculate_statistics(results)
            
            # Save results
            self._save_results(results, stats)
            
            logger.info("JEE benchmark evaluation completed")
            return stats
            
        except Exception as e:
            logger.error(f"Error running benchmark: {e}")
            raise
    
    def _calculate_statistics(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calculate benchmark statistics"""
        try:
            if not results:
                return {"error": "No results to analyze"}
            
            # Overall scores
            overall_scores = [r["evaluation"]["overall_score"] for r in results]
            correctness_scores = [r["evaluation"]["correctness_score"] for r in results]
            completeness_scores = [r["evaluation"]["completeness_score"] for r in results]
            clarity_scores = [r["evaluation"]["clarity_score"] for r in results]
            
            # Timing statistics
            solve_times = [r["solve_time_seconds"] for r in results]
            
            # Source type distribution
            source_types = [r["source_type"] for r in results]
            source_distribution = {st: source_types.count(st) for st in set(source_types)}
            
            # Topic-wise performance
            topic_performance = {}
            for result in results:
                topic = result["topic"]
                if topic not in topic_performance:
                    topic_performance[topic] = []
                topic_performance[topic].append(result["evaluation"]["overall_score"])
            
            topic_averages = {
                topic: sum(scores) / len(scores) 
                for topic, scores in topic_performance.items()
            }
            
            stats = {
                "total_problems": len(results),
                "average_overall_score": sum(overall_scores) / len(overall_scores),
                "average_correctness_score": sum(correctness_scores) / len(correctness_scores),
                "average_completeness_score": sum(completeness_scores) / len(completeness_scores),
                "average_clarity_score": sum(clarity_scores) / len(clarity_scores),
                "average_solve_time": sum(solve_times) / len(solve_times),
                "max_solve_time": max(solve_times),
                "min_solve_time": min(solve_times),
                "source_distribution": source_distribution,
                "topic_performance": topic_averages,
                "problems_above_70_percent": sum(1 for score in overall_scores if score >= 0.7),
                "problems_above_80_percent": sum(1 for score in overall_scores if score >= 0.8),
                "problems_above_90_percent": sum(1 for score in overall_scores if score >= 0.9)
            }
            
            return stats
            
        except Exception as e:
            logger.error(f"Error calculating statistics: {e}")
            return {"error": str(e)}
    
    def _save_results(self, results: List[Dict[str, Any]], stats: Dict[str, Any]):
        """Save benchmark results to files"""
        try:
            # Create benchmark results directory
            results_dir = Path("benchmark/results")
            results_dir.mkdir(exist_ok=True)
            
            timestamp = time.strftime("%Y%m%d_%H%M%S")
            
            # Save detailed results as JSON
            results_file = results_dir / f"jee_benchmark_results_{timestamp}.json"
            with open(results_file, 'w') as f:
                json.dump({
                    "timestamp": timestamp,
                    "statistics": stats,
                    "detailed_results": results
                }, f, indent=2)
            
            # Save results as CSV for analysis
            csv_file = results_dir / f"jee_benchmark_results_{timestamp}.csv"
            df = pd.DataFrame(results)
            df.to_csv(csv_file, index=False)
            
            # Save summary statistics
            stats_file = results_dir / f"jee_benchmark_stats_{timestamp}.json"
            with open(stats_file, 'w') as f:
                json.dump(stats, f, indent=2)
            
            logger.info(f"Results saved to {results_dir}")
            
        except Exception as e:
            logger.error(f"Error saving results: {e}")
    
    def print_summary(self, stats: Dict[str, Any]):
        """Print benchmark summary"""
        print("\n" + "="*60)
        print("JEE BENCHMARK RESULTS SUMMARY")
        print("="*60)
        
        if "error" in stats:
            print(f"Error: {stats['error']}")
            return
        
        print(f"Total Problems Evaluated: {stats['total_problems']}")
        print(f"Average Overall Score: {stats['average_overall_score']:.3f}")
        print(f"Average Correctness Score: {stats['average_correctness_score']:.3f}")
        print(f"Average Completeness Score: {stats['average_completeness_score']:.3f}")
        print(f"Average Clarity Score: {stats['average_clarity_score']:.3f}")
        print(f"Average Solve Time: {stats['average_solve_time']:.2f} seconds")
        
        print(f"\nPerformance Distribution:")
        print(f"Problems ≥ 70%: {stats['problems_above_70_percent']}/{stats['total_problems']}")
        print(f"Problems ≥ 80%: {stats['problems_above_80_percent']}/{stats['total_problems']}")
        print(f"Problems ≥ 90%: {stats['problems_above_90_percent']}/{stats['total_problems']}")
        
        print(f"\nSource Distribution:")
        for source, count in stats['source_distribution'].items():
            print(f"  {source}: {count}")
        
        print(f"\nTopic Performance:")
        for topic, score in stats['topic_performance'].items():
            print(f"  {topic}: {score:.3f}")
        
        print("="*60)

async def main():
    """Main function to run the JEE benchmark"""
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    try:
        # Initialize and run benchmark
        benchmark = JEEBenchmark()
        await benchmark.initialize()
        
        stats = await benchmark.run_benchmark()
        benchmark.print_summary(stats)
        
    except Exception as e:
        logger.error(f"Benchmark failed: {e}")
        print(f"Benchmark failed: {e}")

if __name__ == "__main__":
    asyncio.run(main())