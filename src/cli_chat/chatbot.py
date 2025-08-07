import contextlib
import os
import requests
from pathlib import Path
from typing import List, Optional

from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver
from langgraph.prebuilt import create_react_agent
from langchain_community.document_loaders import DirectoryLoader
from langchain.schema import Document


# Tools
def list_files(directory: str = ".") -> List[str]:
    """List files and directories in the given directory. Default is the current directory."""
    try:
        path = Path(directory).resolve()
        if not path.exists():
            return [f"Error: Directory '{directory}' does not exist"]
        
        items = []
        for item in path.iterdir():
            if item.is_file():
                items.append(f"📄 {item.name}")
            elif item.is_dir():
                items.append(f"📁 {item.name}/")
            else:
                items.append(f"🔗 {item.name}")
        
        return items if items else ["(empty directory)"]
    except PermissionError:
        return [f"Error: Permission denied accessing '{directory}'"]
    except Exception as e:
        return [f"Error listing files in '{directory}': {str(e)}"]


def read_file(file_path: str) -> str:
    """Read and return the contents of a file."""
    try:
        path = Path(file_path).resolve()
        if not path.exists():
            return f"Error: File '{file_path}' does not exist"
        
        if not path.is_file():
            return f"Error: '{file_path}' is not a file"
        
        # Check file size to avoid reading very large files
        file_size = path.stat().st_size
        if file_size > 10 * 1024 * 1024:  # 10MB limit
            return f"Error: File '{file_path}' is too large ({file_size / 1024 / 1024:.1f}MB). Maximum size is 10MB."
        
        # Try different encodings
        encodings = ['utf-8', 'latin-1', 'cp1252']
        for encoding in encodings:
            try:
                with open(path, 'r', encoding=encoding) as f:
                    content = f.read()
                    return f"File: {file_path}\nSize: {len(content)} characters\n\n{content}"
            except UnicodeDecodeError:
                continue
        
        return f"Error: Could not read file '{file_path}' with any supported encoding"
    
    except PermissionError:
        return f"Error: Permission denied reading file '{file_path}'"
    except Exception as e:
        return f"Error reading file '{file_path}': {str(e)}"


def load_documents_from_directory(directory: str, file_pattern: str = "**/*", max_files: int = 50) -> str:
    """Load documents from a directory using the Unstructured API.
    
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
        
        # Get API URL from environment
        api_url = os.getenv("UNSTRUCTURED_API_URL", "http://localhost:8000/general/v0/general")
        api_key = os.getenv("UNSTRUCTURED_API_KEY", "")
        
        if not api_url:
            return "Error: UNSTRUCTURED_API_URL not configured in environment"
        
        # Process files using the API
        documents = []
        processed_files = 0
        
        for file_path in matching_files:
            if not file_path.is_file():
                continue
                
            try:
                # Check file size
                file_size = file_path.stat().st_size
                if file_size > 50 * 1024 * 1024:  # 50MB limit for API
                    continue
                
                # Prepare the file for API upload
                with open(file_path, 'rb') as f:
                    files = {'files': (file_path.name, f, 'application/octet-stream')}
                    headers = {}
                    if api_key:
                        headers['Authorization'] = f'Bearer {api_key}'
                    
                    # Make API request
                    response = requests.post(api_url, files=files, headers=headers, timeout=30)
                    
                    if response.status_code == 200:
                        result = response.json()
                        if result and len(result) > 0:
                            # Extract text content from API response
                            for element in result:
                                if 'text' in element and element['text'].strip():
                                    doc = Document(
                                        page_content=element['text'],
                                        metadata={
                                            'source': str(file_path),
                                            'file_type': file_path.suffix,
                                            'file_size': file_size
                                        }
                                    )
                                    documents.append(doc)
                            processed_files += 1
                    else:
                        print(f"Warning: API request failed for {file_path.name}: {response.status_code}")
                        
            except Exception as e:
                print(f"Warning: Error processing {file_path.name}: {str(e)}")
                continue
        
        if not documents:
            return f"No documents could be processed from '{directory}' matching pattern '{file_pattern}'"
        
        # Format the results
        result = f"Loaded {len(documents)} documents from {processed_files} files in '{directory}':\n\n"
        
        for i, doc in enumerate(documents[:10], 1):  # Show first 10 documents
            source = doc.metadata.get('source', 'Unknown')
            content_preview = doc.page_content[:200] + "..." if len(doc.page_content) > 200 else doc.page_content
            result += f"{i}. {source}\n   Preview: {content_preview}\n\n"
        
        if len(documents) > 10:
            result += f"... and {len(documents) - 10} more documents"
        
        return result
    
    except Exception as e:
        return f"Error loading documents from '{directory}': {str(e)}"


def get_file_info(file_path: str) -> str:
    """Get detailed information about a file or directory."""
    try:
        path = Path(file_path).resolve()
        if not path.exists():
            return f"Error: Path '{file_path}' does not exist"
        
        info = f"Path: {path}\n"
        info += f"Absolute Path: {path.absolute()}\n"
        
        if path.is_file():
            stat = path.stat()
            info += f"Type: File\n"
            info += f"Size: {stat.st_size} bytes ({stat.st_size / 1024:.1f} KB)\n"
            info += f"Modified: {stat.st_mtime}\n"
            info += f"Created: {stat.st_ctime}\n"
            
            # Try to detect file type
            suffix = path.suffix.lower()
            if suffix in ['.py', '.js', '.ts', '.java', '.cpp', '.c', '.h']:
                info += f"Type: Source code ({suffix})\n"
            elif suffix in ['.txt', '.md', '.rst']:
                info += f"Type: Text document ({suffix})\n"
            elif suffix in ['.pdf', '.doc', '.docx']:
                info += f"Type: Document ({suffix})\n"
            elif suffix in ['.jpg', '.jpeg', '.png', '.gif']:
                info += f"Type: Image ({suffix})\n"
            else:
                info += f"Type: Unknown ({suffix})\n"
                
        elif path.is_dir():
            stat = path.stat()
            info += f"Type: Directory\n"
            info += f"Modified: {stat.st_mtime}\n"
            info += f"Created: {stat.st_ctime}\n"
            
            # Count files and subdirectories
            try:
                items = list(path.iterdir())
                files = sum(1 for item in items if item.is_file())
                dirs = sum(1 for item in items if item.is_dir())
                info += f"Contents: {files} files, {dirs} subdirectories\n"
            except PermissionError:
                info += "Contents: Permission denied\n"
        
        else:
            info += f"Type: Other (symlink, etc.)\n"
        
        return info
    
    except Exception as e:
        return f"Error getting info for '{file_path}': {str(e)}"


# Create the ReAct Agent with enhanced tools
graph = create_react_agent(
    "anthropic:claude-sonnet-4-20250514",  # First parameter is the llm model to use
    tools=[
        list_files,
        read_file, 
        load_documents_from_directory,
        get_file_info
    ],  # Second parameter is the tools to use
    prompt="You are a helpful assistant with the ability to interact with the file system. You can list files, read file contents, load documents from directories using the Unstructured API, and get file information. Use these tools to help users explore and understand their file system.",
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
