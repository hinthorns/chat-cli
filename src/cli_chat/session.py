import asyncio
import sys
import uuid
from pathlib import Path

from cli_chat.chatbot import with_graph


def get_or_create_thread_id(continue_conversation: bool) -> str:
    """Get existing thread ID or create a new one"""
    home = Path.home()
    threads_dir = home / ".cli_chat" / "threads"
    threads_dir.mkdir(parents=True, exist_ok=True)

    latest_thread_file = threads_dir / "latest"

    if continue_conversation and latest_thread_file.exists():
        thread_id = latest_thread_file.read_text().strip()
        print(f"Continuing conversation from thread: {thread_id[:8]}...")
    else:
        thread_id = str(uuid.uuid4())
        latest_thread_file.write_text(thread_id)
        if continue_conversation:
            print("No previous conversation found, starting new one.")

    return thread_id


async def interactive_chat(thread_id: str):
    """Run the interactive chat loop"""
    async with with_graph() as graph:
        config = {"configurable": {"thread_id": thread_id}}

        while True:
            try:
                # Get user input (blocking, but will be interrupted by signals)
                user_input = input("You: ")

                if user_input.lower() in ["exit", "quit", "bye"]:
                    return

                if not user_input.strip():
                    continue

                print("Assistant: ", end="", flush=True)

                final_answer = None

                async for update in graph.astream(
                    {"messages": [{"role": "user", "content": user_input}]},
                    config=config,
                    stream_mode="updates",
                ):
                    # Every update is a dict keyed by node-names that ran in that step
                    if "agent" not in update:  # we only care about the LLM node
                        continue

                    # The agent node always returns {"messages": [...]}
                    ai_msg = update["agent"]["messages"][-1]

                    # If the agent call still contains a tool-call it's NOT the final turn.
                    # The final turn is the first assistant message that has **no** tool_calls.
                    if not getattr(ai_msg, 'tool_calls', None):
                        final_answer = ai_msg.content  # save the full text

                # Outside the loop we know we have the finished answer.
                if final_answer is not None:
                    print(final_answer, flush=True)

                print()  # New line after response

            except EOFError:
                # Handle Ctrl+D
                break
            except KeyboardInterrupt:
                # Handle Ctrl+C
                break
            except Exception as e:
                print(f"\nError processing message: {e}")
                continue

    print("\nChat session ended.")


async def chat(continue_conversation: bool):
    """Run the interactive chat session"""
    try:
        thread_id = get_or_create_thread_id(continue_conversation)
        print(f"Starting chat session (thread: {thread_id[:8]}...)")
        print("Type 'exit' or press Ctrl+C to quit\n")
        task = asyncio.create_task(interactive_chat(thread_id))

        await task

    except KeyboardInterrupt:
        print("\nGoodbye!")
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)
