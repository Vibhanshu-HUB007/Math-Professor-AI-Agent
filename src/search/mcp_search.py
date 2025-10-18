"""
Model Context Protocol (MCP) integration for web search capabilities
"""
import os
import json
import logging
from typing import List, Dict, Any, Optional
import httpx
import asyncio
from tavily import TavilyClient

from src.models.schemas import SearchResult

logger = logging.getLogger(__name__)

class MCPSearchProvider:
    """
    MCP-based search provider for mathematical content
    """
    
    def __init__(self):
        self.tavily_client = None
        self.search_engines = []
        self._initialize_search_engines()
    
    def _initialize_search_engines(self):
        """Initialize available search engines"""
        try:
            # Initialize Tavily for web search
            tavily_api_key = os.getenv("TAVILY_API_KEY")
            if tavily_api_key:
                self.tavily_client = TavilyClient(api_key=tavily_api_key)
                self.search_engines.append("tavily")
                logger.info("Tavily search engine initialized")
            
            # Add other MCP search providers here
            # Example: Serper, Exa, etc.
            
        except Exception as e:
            logger.error(f"Error initializing search engines: {e}")
    
    async def search_math_content(self, query: str, max_results: int = 5) -> List[SearchResult]:
        """
        Search for mathematical content using MCP providers
        
        Args:
            query: Search query
            max_results: Maximum number of results to return
            
        Returns:
            List of SearchResult objects
        """
        try:
            # Enhance query for mathematical content
            enhanced_query = self._enhance_math_query(query)
            
            results = []
            
            # Search using Tavily
            if "tavily" in self.search_engines:
                tavily_results = await self._search_tavily(enhanced_query, max_results)
                results.extend(tavily_results)
            
            # Filter and rank results
            filtered_results = self._filter_math_results(results)
            
            # Sort by relevance score
            filtered_results.sort(key=lambda x: x.relevance_score, reverse=True)
            
            return filtered_results[:max_results]
            
        except Exception as e:
            logger.error(f"Error in MCP search: {e}")
            return []
    
    def _enhance_math_query(self, query: str) -> str:
        """
        Enhance the search query for better mathematical content retrieval
        """
        math_keywords = [
            "mathematics", "math", "solution", "step by step", 
            "explanation", "tutorial", "how to solve"
        ]
        
        # Add mathematical context if not present
        query_lower = query.lower()
        has_math_context = any(keyword in query_lower for keyword in math_keywords)
        
        if not has_math_context:
            enhanced_query = f"mathematics {query} step by step solution"
        else:
            enhanced_query = f"{query} step by step explanation"
        
        return enhanced_query
    
    async def _search_tavily(self, query: str, max_results: int) -> List[SearchResult]:
        """Search using Tavily API"""
        try:
            if not self.tavily_client:
                return []
            
            # Perform search with educational focus
            response = self.tavily_client.search(
                query=query,
                search_depth="advanced",
                max_results=max_results,
                include_domains=["khanacademy.org", "mathway.com", "wolframalpha.com", 
                               "brilliant.org", "coursera.org", "edx.org", "mit.edu",
                               "stanford.edu", "mathworld.wolfram.com", "wikipedia.org"],
                exclude_domains=["reddit.com", "quora.com", "yahoo.com"]
            )
            
            results = []
            for item in response.get("results", []):
                result = SearchResult(
                    title=item.get("title", ""),
                    content=item.get("content", ""),
                    url=item.get("url", ""),
                    relevance_score=item.get("score", 0.5)
                )
                results.append(result)
            
            logger.info(f"Tavily search returned {len(results)} results")
            return results
            
        except Exception as e:
            logger.error(f"Error in Tavily search: {e}")
            return []
    
    def _filter_math_results(self, results: List[SearchResult]) -> List[SearchResult]:
        """
        Filter search results to ensure they contain mathematical content
        """
        filtered_results = []
        
        math_indicators = [
            "equation", "formula", "solve", "calculate", "derivative", "integral",
            "theorem", "proof", "mathematics", "algebra", "geometry", "calculus",
            "statistics", "probability", "step", "solution", "answer"
        ]
        
        for result in results:
            # Check title and content for mathematical indicators
            text_to_check = f"{result.title} {result.content}".lower()
            
            math_score = sum(1 for indicator in math_indicators 
                           if indicator in text_to_check)
            
            # Require at least 2 mathematical indicators
            if math_score >= 2:
                # Adjust relevance score based on math content
                result.relevance_score = min(1.0, result.relevance_score + (math_score * 0.1))
                filtered_results.append(result)
        
        logger.info(f"Filtered {len(filtered_results)} mathematical results from {len(results)} total")
        return filtered_results
    
    async def extract_solution_from_url(self, url: str) -> Optional[str]:
        """
        Extract mathematical solution content from a URL
        """
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(url)
                response.raise_for_status()
                
                # Basic content extraction (could be enhanced with BeautifulSoup)
                content = response.text
                
                # Extract relevant mathematical content
                # This is a simplified extraction - could be improved with proper parsing
                if len(content) > 1000:
                    # Try to find the main content area
                    start_markers = ["<main", "<article", "<div class=\"content"]
                    end_markers = ["</main>", "</article>", "</div>"]
                    
                    for start_marker in start_markers:
                        start_idx = content.find(start_marker)
                        if start_idx != -1:
                            for end_marker in end_markers:
                                end_idx = content.find(end_marker, start_idx)
                                if end_idx != -1:
                                    extracted = content[start_idx:end_idx]
                                    # Remove HTML tags (basic)
                                    import re
                                    clean_content = re.sub(r'<[^>]+>', '', extracted)
                                    return clean_content[:2000]  # Limit content length
                
                return content[:1000]  # Fallback to first 1000 characters
                
        except Exception as e:
            logger.error(f"Error extracting content from {url}: {e}")
            return None
    
    def get_search_capabilities(self) -> Dict[str, Any]:
        """Get information about available search capabilities"""
        return {
            "available_engines": self.search_engines,
            "mcp_enabled": len(self.search_engines) > 0,
            "supported_domains": [
                "khanacademy.org", "mathway.com", "wolframalpha.com",
                "brilliant.org", "coursera.org", "edx.org", "mit.edu",
                "stanford.edu", "mathworld.wolfram.com", "wikipedia.org"
            ],
            "max_results_per_search": 10,
            "search_depth": "advanced"
        }

class MCPServerManager:
    """
    Manager for MCP server connections and tool execution
    """
    
    def __init__(self):
        self.servers = {}
        self.tools = {}
    
    async def initialize_mcp_servers(self):
        """Initialize MCP servers from configuration"""
        try:
            # Load MCP configuration
            mcp_config = self._load_mcp_config()
            
            for server_name, config in mcp_config.get("mcpServers", {}).items():
                if not config.get("disabled", False):
                    await self._connect_mcp_server(server_name, config)
            
            logger.info(f"Initialized {len(self.servers)} MCP servers")
            
        except Exception as e:
            logger.error(f"Error initializing MCP servers: {e}")
    
    def _load_mcp_config(self) -> Dict[str, Any]:
        """Load MCP configuration from file"""
        try:
            # Try workspace-level config first
            workspace_config_path = ".kiro/settings/mcp.json"
            if os.path.exists(workspace_config_path):
                with open(workspace_config_path, 'r') as f:
                    return json.load(f)
            
            # Fallback to user-level config
            user_config_path = os.path.expanduser("~/.kiro/settings/mcp.json")
            if os.path.exists(user_config_path):
                with open(user_config_path, 'r') as f:
                    return json.load(f)
            
            # Return default config if no file found
            return {
                "mcpServers": {
                    "tavily-search": {
                        "command": "uvx",
                        "args": ["tavily-mcp-server@latest"],
                        "env": {"TAVILY_API_KEY": os.getenv("TAVILY_API_KEY", "")},
                        "disabled": False,
                        "autoApprove": ["search"]
                    }
                }
            }
            
        except Exception as e:
            logger.error(f"Error loading MCP config: {e}")
            return {}
    
    async def _connect_mcp_server(self, server_name: str, config: Dict[str, Any]):
        """Connect to an MCP server"""
        try:
            # This is a simplified MCP connection
            # In a real implementation, you would use the MCP protocol
            logger.info(f"Connecting to MCP server: {server_name}")
            
            # Store server configuration
            self.servers[server_name] = {
                "config": config,
                "status": "connected",
                "tools": config.get("autoApprove", [])
            }
            
            # Register available tools
            for tool in config.get("autoApprove", []):
                self.tools[f"{server_name}:{tool}"] = {
                    "server": server_name,
                    "tool": tool,
                    "auto_approved": True
                }
            
        except Exception as e:
            logger.error(f"Error connecting to MCP server {server_name}: {e}")
    
    async def execute_mcp_tool(self, tool_name: str, parameters: Dict[str, Any]) -> Any:
        """Execute an MCP tool"""
        try:
            if tool_name not in self.tools:
                raise ValueError(f"Tool {tool_name} not available")
            
            tool_info = self.tools[tool_name]
            server_name = tool_info["server"]
            
            # This is a simplified tool execution
            # In a real implementation, you would use the MCP protocol
            logger.info(f"Executing MCP tool: {tool_name} with parameters: {parameters}")
            
            # For now, return a mock response
            return {
                "success": True,
                "result": f"Executed {tool_name} on server {server_name}",
                "parameters": parameters
            }
            
        except Exception as e:
            logger.error(f"Error executing MCP tool {tool_name}: {e}")
            return {"success": False, "error": str(e)}