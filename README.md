# Math Professor Agent - Agentic RAG System

A comprehensive mathematical education system that combines knowledge base retrieval, web search capabilities, and human-in-the-loop feedback mechanisms.

## Architecture Overview

- **AI Gateway with Guardrails**: Input/output filtering for educational content
- **Knowledge Base**: Vector database with mathematical problems and solutions
- **Routing Agent**: Intelligent routing between KB and web search
- **MCP Integration**: Model Context Protocol for web search
- **Human-in-the-Loop**: Feedback mechanism for continuous improvement
- **FastAPI Backend**: RESTful API for the agent system
- **React Frontend**: Interactive user interface

## Quick Start

1. Install dependencies: `pip install -r requirements.txt`
2. Set up environment variables in `.env`
3. Run the backend: `uvicorn main:app --reload`
4. Start the frontend: `cd frontend && npm start`

## Features

- Mathematical problem solving with step-by-step explanations
- Knowledge base retrieval with vector similarity search
- Web search fallback using MCP
- Input/output guardrails for content filtering
- Human feedback integration for model improvement
- JEE benchmark evaluation (bonus feature)