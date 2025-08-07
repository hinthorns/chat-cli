import contextlib
from pathlib import Path

from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver
from langgraph.prebuilt import create_react_agent
from langchain_community.document_loaders import DirectoryLoader
from langchain_unstructured import UnstructuredLoader
from langchain_community.tools.file_management.list_dir import ListDirectoryTool
from langchain_community.tools.file_management.read import ReadFileTool


def load_documents_from_directory(directory: str, file_pattern: str = "**/*") -> str:
    """Load documents from a directory using DirectoryLoader and UnstructuredLoader.
    
    Args:
        directory: Path to the directory to load documents from
        file_pattern: Glob pattern to match files (default: all files recursively)
    """
    try:
        # Use DirectoryLoader with UnstructuredLoader - let it handle all the complexity
        loader = DirectoryLoader(
            directory,
            glob=file_pattern,
            loader_cls=UnstructuredLoader,
            show_progress=False,
            use_multithreading=True,
            silent_errors=True
        )
        
        documents = loader.load()
        
        if not documents:
            return f"No documents found in '{directory}' matching pattern '{file_pattern}'"
        
        # Return structured information for the agent to process
        result = f"Successfully loaded {len(documents)} documents from '{directory}' with pattern '{file_pattern}':\n\n"
        
        for i, doc in enumerate(documents, 1):
            source = doc.metadata.get('source', 'Unknown')
            content_length = len(doc.page_content)
            result += f"{i}. {source} ({content_length} characters)\n"
        
        return result
    
    except Exception as e:
        return f"Error loading documents from '{directory}': {str(e)}"


# Create the ReAct Agent with built-in tools
graph = create_react_agent(
    "anthropic:claude-sonnet-4-20250514",
    tools=[
        ListDirectoryTool(),
        ReadFileTool(),
        load_documents_from_directory
    ],
    prompt="You are a helpful assistant with the ability to interact with the file system. You can list directories, read file contents, and load documents from directories. Use these tools to help users explore and understand their file system. When loading documents, you can then read specific files or provide summaries as needed.",
)


@contextlib.asynccontextmanager
async def with_graph():
    home = Path.home()
    checkpoint_dir = home / ".cli_chat" / "threads"
    checkpoint_dir.mkdir(parents=True, exist_ok=True)
    async with AsyncSqliteSaver.from_conn_string(
        str(checkpoint_dir / "checkpoints.db")
    ) as checkpointer:
        yield graph.copy({"checkpointer": checkpointer})
