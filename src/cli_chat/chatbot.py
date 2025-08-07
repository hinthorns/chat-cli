import contextlib
import os
from pathlib import Path

import aiofiles
from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver
from langgraph.prebuilt import create_react_agent
from langchain_community.tools.file_management.list_dir import ListDirectoryTool
from langchain_unstructured import UnstructuredLoader


async def create_file_summary(file_path: str, head_lines: int = 10, tail_lines: int = 10) -> str:
    """Create a summary file by extracting head and tail lines from a text file.
    
    Args:
        file_path: Path to the file to summarize
        head_lines: Number of lines to take from the beginning (default: 10)
        tail_lines: Number of lines to take from the end (default: 10)
    """
    try:
        path = Path(file_path).resolve()
        if not path.exists():
            return f"Error: File '{file_path}' does not exist"
        
        if not path.is_file():
            return f"Error: '{file_path}' is not a file"
        
        # Check if it's a text file (simple check)
        if path.suffix.lower() in ['.pdf', '.doc', '.docx', '.xlsx', '.zip', '.tar', '.gz']:
            return f"Error: '{file_path}' is not a text file. Use unstructured_loader for binary files."
        
        # Read the file asynchronously and get total lines
        lines = []
        async with aiofiles.open(path, 'r', encoding='utf-8', errors='ignore') as f:
            async for line in f:
                lines.append(line)
        
        total_lines = len(lines)
        
        if total_lines == 0:
            return f"Error: File '{file_path}' is empty"
        
        # Calculate actual lines to take
        actual_head = min(head_lines, total_lines)
        actual_tail = min(tail_lines, total_lines)
        
        # Extract head and tail
        head_content = lines[:actual_head]
        tail_content = lines[-actual_tail:] if actual_tail > 0 else []
        
        # Create summary content
        summary_lines = []
        summary_lines.append(f"# Summary of {path.name}")
        summary_lines.append(f"# Original file: {path}")
        summary_lines.append(f"# Total lines: {total_lines}")
        summary_lines.append(f"# Head lines: {actual_head}")
        summary_lines.append(f"# Tail lines: {actual_tail}")
        summary_lines.append("")
        
        if head_content:
            summary_lines.append("## HEAD (beginning of file)")
            summary_lines.extend(head_content)
            summary_lines.append("")
        
        if tail_content and (actual_tail < total_lines or actual_head < total_lines):
            summary_lines.append("## TAIL (end of file)")
            summary_lines.extend(tail_content)
            summary_lines.append("")
        
        if actual_head + actual_tail < total_lines:
            skipped_lines = total_lines - actual_head - actual_tail
            summary_lines.append(f"## SKIPPED")
            summary_lines.append(f"# ... {skipped_lines} lines omitted ...")
        
        # Create output filename
        output_path = path.with_suffix(f"{path.suffix}.summary.txt")
        
        # Write summary file asynchronously
        async with aiofiles.open(output_path, 'w', encoding='utf-8') as f:
            await f.writelines(summary_lines)
        
        return f"Successfully created summary file: {output_path}\n" \
               f"Original file: {path.name} ({total_lines} lines)\n" \
               f"Summary: {len(summary_lines)} lines (head: {actual_head}, tail: {actual_tail})"
        
    except Exception as e:
        return f"Error creating summary for '{file_path}': {str(e)}"


async def unstructured_loader(file_path: str) -> str:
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
        
        # Load the document asynchronously
        documents = []
        async for doc in loader.alazy_load():
            documents.append(doc)
        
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
        unstructured_loader,
        create_file_summary
    ],
    prompt="You are a helpful assistant with the ability to interact with the file system. You can list directories, load documents using the UnstructuredLoader, and create file summaries by extracting head and tail lines. Use these tools to help users explore and understand their file system. For large text files, consider using create_file_summary to get a quick overview.",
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
