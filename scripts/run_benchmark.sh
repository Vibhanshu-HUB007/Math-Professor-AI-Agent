#!/bin/bash

# JEE Benchmark Runner Script
# This script runs the JEE benchmark evaluation

echo "Starting JEE Benchmark Evaluation..."
echo "=================================="

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies if needed
echo "Installing dependencies..."
pip install -r requirements.txt

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "Error: .env file not found. Please copy .env.example to .env and configure your API keys."
    exit 1
fi

# Create results directory
mkdir -p benchmark/results

# Run the benchmark
echo "Running JEE benchmark..."
python benchmark/jee_benchmark.py

# Check if benchmark completed successfully
if [ $? -eq 0 ]; then
    echo "Benchmark completed successfully!"
    echo "Results saved in benchmark/results/"
    
    # Show latest results
    latest_result=$(ls -t benchmark/results/jee_benchmark_stats_*.json | head -1)
    if [ -f "$latest_result" ]; then
        echo "Latest results summary:"
        cat "$latest_result"
    fi
else
    echo "Benchmark failed. Check the logs for errors."
    exit 1
fi