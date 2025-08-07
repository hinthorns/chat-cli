import contextlib
import os
from pathlib import Path
from typing import List

from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver
from langgraph.prebuilt import create_react_agent
from langchain_community.document_loaders import DirectoryLoader
from langchain_unstructured import UnstructuredLoader
from langchain_community.tools.file_management.list_dir import ListDirectoryTool
from langchain_community.tools.file_management.read import ReadFileTool
from langchain.schema import Document


def load_documents_from_directory(directory: str, file_pattern: str = "**/*", max_files: int = 50) -> str:
    """Load documents from a directory using DirectoryLoader and UnstructuredLoader.
    
    Args:
        directory: Path to the directory to load documents from
        file_pattern: Glob pattern to match files (default: all files recursively)
        max_files: Maximum number of files to process (default: 50)
    """
    try:
        path = Path(directory).resolve()
        if not path.exists():
            return f"Error: Directory '{directory}' does not exist"
        
        if not path.is_dir():
            return f"Error: '{directory}' is not a directory"
        
        # Count files first to check if we're within limits
        matching_files = list(path.glob(file_pattern))
        if len(matching_files) > max_files:
            return f"Error: Too many files ({len(matching_files)}) match pattern '{file_pattern}'. Maximum allowed is {max_files}."
        
        # Use DirectoryLoader with UnstructuredLoader
        loader = DirectoryLoader(
            str(path),
            glob=file_pattern,
            loader_cls=UnstructuredLoader,
            show_progress=False,
            use_multithreading=True,
            silent_errors=True
        )
        
        documents = loader.load()
        
        if not documents:
            return f"No documents found in '{directory}' matching pattern '{file_pattern}'"
        
        # Format the results
        result = f"Loaded {len(documents)} documents from '{directory}':\n\n"
        
        for i, doc in enumerate(documents[:10], 1):  # Show first 10 documents
            source = doc.metadata.get('source', 'Unknown')
            content_preview = doc.page_content[:200] + "..." if len(doc.page_content) > 200 else doc.page_content
            result += f"{i}. {source}\n   Preview: {content_preview}\n\n"
        
        if len(documents) > 10:
            result += f"... and {len(documents) - 10} more documents"
        
        return result
    
    except Exception as e:
        return f"Error loading documents from '{directory}': {str(e)}"


# Create the ReAct Agent with built-in tools
graph = create_react_agent(
    "anthropic:claude-sonnet-4-20250514",  # First parameter is the llm model to use
    tools=[
        ListDirectoryTool(),
        ReadFileTool(),
        load_documents_from_directory
    ],  # Second parameter is the tools to use
    prompt="You are a helpful assistant with the ability to interact with the file system. You can list directories, read file contents, and load documents from directories using the Unstructured API. Use these tools to help users explore and understand their file system.",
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
