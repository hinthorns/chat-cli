import asyncio
import click
from dotenv import load_dotenv
load_dotenv()

@click.group(invoke_without_command=True)
@click.pass_context
def cli(ctx):
    if ctx.invoked_subcommand is None:
        ctx.invoke(chat)


@cli.command()
@click.option(
    "-c",
    "--continue",
    "continue_chat",
    is_flag=True,
    help="Continue the latest conversation",
)
def chat(continue_chat: bool):
    """Start an interactive chat session"""
    from cli_chat.session import chat

    asyncio.run(chat(continue_chat))


def main():
    cli()
