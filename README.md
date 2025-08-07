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

### 1. List Files (`list_files`)
- Browse directories and see files/folders
- Shows file types with emoji indicators (📄 for files, 📁 for directories)
- Handles permission errors gracefully

**Example usage:**
```
You: List the files in the current directory
Assistant: I'll list the files in the current directory for you.
```

### 2. Read Files (`read_file`)
- Read the contents of any text file
- Supports multiple encodings (UTF-8, Latin-1, CP1252)
- 10MB file size limit for performance
- Shows file size and content

**Example usage:**
```
You: Read the main.py file
Assistant: I'll read the main.py file for you.
```

### 3. Load Documents (`load_documents_from_directory`)
- Load and process documents from directories using the Unstructured API
- Supports various file formats (PDF, DOC, HTML, Markdown, etc.)
- Configurable file patterns and limits
- Provides document previews and metadata
- Uses Docker-hosted Unstructured API service

**Example usage:**
```
You: Load all Python files from the src directory
Assistant: I'll load the Python files from the src directory for you.
```

### 4. File Information (`get_file_info`)
- Get detailed information about files and directories
- Shows file size, type, modification dates
- Detects file types based on extensions
- Counts files and subdirectories

**Example usage:**
```
You: Get information about the README.md file
Assistant: I'll get detailed information about the README.md file for you.
```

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
- **Unstructured API**: Document processing (Docker container)
- **Click**: CLI interface
- **SQLite**: Conversation persistence
- **Requests**: HTTP client for API calls

## Architecture

- **Agent**: ReAct agent with file system tools
- **Memory**: SQLite-based checkpointing
- **Tools**: File system interaction capabilities
- **UI**: Interactive command-line interface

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
