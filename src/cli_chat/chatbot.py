import contextlib
import os
from pathlib import Path

from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver
from langgraph.prebuilt import create_react_agent
from langchain_community.tools.file_management.list_dir import ListDirectoryTool
from langchain_unstructured import UnstructuredLoader


def unstructured_loader(file_path: str) -> str:
    """Load a document using the UnstructuredLoader.
    
    Args:
        file_path: Path to the file to load
    """
    try:
        path = Path(file_path).resolve()
        if not path.exists():
            return f"Error: File '{file_path}' does not exist"
        
        if not path.is_file():
            return f"Error: '{file_path}' is not a file"
        
        # Get API configuration from environment
        api_url = os.getenv("UNSTRUCTURED_API_URL", "https://api.unstructured.io/general/v0/general")
        api_key = os.getenv("UNSTRUCTURED_API_KEY", "")
        
        # Use the proper UnstructuredLoader with API configuration
        loader = UnstructuredLoader(
            file_path=str(path),
            partition_via_api=True,  # Use API instead of local processing
            strategy="fast",
            url=api_url,  # Use the configured URL
            api_key=api_key if api_key else None  # Only pass if not empty
        )
        
        # Load the document
        documents = list(loader.lazy_load())
        
        if not documents:
            return f"No content extracted from '{file_path}'"
        
        # Combine all document content
        combined_text = "\n\n".join([doc.page_content for doc in documents])
        
        return f"Successfully loaded '{file_path}' ({len(combined_text)} characters):\n\n{combined_text}"
        
    except Exception as e:
        return f"Error loading '{file_path}': {str(e)}"


# Create the ReAct Agent with minimal tools
graph = create_react_agent(
    "anthropic:claude-sonnet-4-20250514",
    tools=[
        ListDirectoryTool(),
        unstructured_loader
    ],
    prompt="You are a helpful assistant with the ability to interact with the file system. You can list directories and load documents using the UnstructuredLoader. Use these tools to help users explore and understand their file system.",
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
