# Chat Agent CLI

A powerful command-line chatbot with file system interaction capabilities, built with LangChain and LangGraph.

## Features

- **Interactive Chat**: Natural conversation with Claude Sonnet 4
- **File System Tools**: Browse, read, and analyze files and directories
- **Document Loading**: Load and process documents using UnstructuredLoader
- **Conversation Memory**: Continue previous conversations across sessions
- **Checkpointing**: Persistent conversation state using SQLite

## File System Capabilities

The chatbot can interact with your file system using the following tools:

### 1. List Directories (`ListDirectoryTool`)
- Browse directories and see files/folders
- Built-in LangChain tool for directory listing
- Handles permission errors gracefully


## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd chat-agent-cli
```

2. Install dependencies using uv:
```bash
uv sync
```

3. Start the Unstructured API service:
```bash
docker-compose up -d
```

4. Set up your environment variables:
```bash
cp .env.example .env
# Edit .env with your API keys
```

## Usage

### Start a new chat session:
```bash
python main.py chat
```

### Continue a previous conversation:
```bash
python main.py chat --continue
```

### Example conversation:
```
You: List the files in the current directory
Assistant: I'll list the files in the current directory for you.

📄 main.py
📄 pyproject.toml
📄 README.md
📁 src/
📁 .venv/

You: Read the README.md file
Assistant: I'll read the README.md file for you.

File: README.md
Size: 1234 characters

# Chat Agent CLI
A powerful command-line chatbot...

You: Load all Python files from the src directory
Assistant: I'll load the Python files from the src directory for you.

Loaded 5 documents from 'src':
1. src/cli_chat/__init__.py
   Preview: import asyncio...
2. src/cli_chat/chatbot.py
   Preview: import contextlib...
...
```

## Configuration

The chatbot uses the following environment variables:
- `ANTHROPIC_API_KEY`: Your Anthropic API key for Claude access

## Dependencies

- **LangChain**: Core LLM framework
- **LangGraph**: Agent orchestration
- **LangChain Community**: Built-in file management tools
- **LangChain Unstructured**: Document processing with Unstructured API
- **Click**: CLI interface
- **SQLite**: Conversation persistence

## Architecture

- **Agent**: ReAct agent with built-in LangChain tools
- **Memory**: SQLite-based checkpointing
- **Tools**: ListDirectoryTool and UnstructuredLoader
- **UI**: Interactive command-line interface
- **Document Processing**: Unstructured API service (Docker container)

## Security

- File access is limited to the user's permissions
- Large files (>10MB) are rejected for performance
- Sensitive files should be protected with appropriate permissions

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

[Add your license here]
