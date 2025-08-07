#!/usr/bin/env python3
"""
Main entry point for the Chatbot Agent application.

This script provides a convenient way to run the chatbot with proper
configuration and error handling.
"""

import sys
import logging
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.cli_chat import cli
if __name__ == "__main__":
    # Set up basic logging
    # logging.basicConfig(
    #     level=logging.INFO,
    #     format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    # )
    
    # Run the CLI
    cli() 