import contextlib

from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver
from langgraph.prebuilt import create_react_agent
from langchain_community.document_loaders import DirectoryLoader
from langchain_unstructured import UnstructuredLoader
from pathlib import Path
import os


# Tools
def list_files(directory: str = ".") -> list[str]:
    """List files in the given directory. Default is the current directory."""
    return os.listdir(directory)

# Create the ReAct Agent
graph = create_react_agent(
    "anthropic:claude-sonnet-4-20250514", # First parameter is the llm model to use
    tools=[list_files], # Second parameter is the tools to use
    prompt="You are a helpful assistant",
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
