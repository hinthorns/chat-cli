#!/usr/bin/env python3
"""
Main entry point for the Chatbot Agent application.

This script provides a convenient way to run the chatbot with proper
configuration and error handling.
"""

import sys
import logging
from pathlib import Path

# Configure logging BEFORE importing any other modules
logging.basicConfig(
    level=logging.WARNING,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Suppress specific noisy loggers
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("unstructured-client").setLevel(logging.WARNING)
logging.getLogger("langchain").setLevel(logging.WARNING)
logging.getLogger("langgraph").setLevel(logging.WARNING)
logging.getLogger("urllib3").setLevel(logging.WARNING)

from dotenv import load_dotenv

load_dotenv()

sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.cli_chat import cli
if __name__ == "__main__":
    # Run the CLI
    cli() 