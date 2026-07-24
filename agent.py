import json
import re
import time
from rich.console import Console
from rich.markdown import Markdown
from llm_client import chat_stream
from tools import get_all_definitions, execute_tool
from permissions import ask_permission
from context import truncate_tool_result, compact_messages
from logger import get_logger

console = Console()
log = get_logger("agent")

TOOL_JSON_PATTERN = re.compile(
    r'\{\s*"name"\s*:\s*"([^"]+)"\s*,\s*"arguments"\s*:\s*(\{.*?\})\s*\}',
    re.DOTALL
)


def _parse_tool_calls(text):
    if not text:
        return None, text
    match = TOOL_JSON_PATTERN.search(text)
    if not match:
        return None, text
    name = match.group(1)
    try:
        args = json.loads(match.group(2))
    except json.JSONDecodeError:
        return None, text
    before = text[:match.start()].strip()
    after = text[match.end():].strip()
    return {"name": name, "arguments": args}, before or after


def run_agent_loop(client, model, messages):
    tools = get_all_definitions()
    start = time.time()

    while True:
        with console.status("[dim]...[/dim]", spinner="dots"):
            response = chat_stream(client, model, messages)

        content = response.get("content", "")
        messages.append(response)

        tool_call, remaining = _parse_tool_calls(content)

        if not tool_call:
            elapsed = time.time() - start
            return content, elapsed

        if remaining:
            console.print(Markdown(remaining))
            console.print()

        name = tool_call["name"]
        args = tool_call["arguments"]

        log.info("Tool call: %s args=%s", name, args)

        if not ask_permission(name, args):
            result = "[yellow]cancelado[/yellow]"
            log.info("Tool cancelada: %s", name)
        else:
            try:
                with console.status(f"[dim]{name}...[/dim]", spinner="dots"):
                    result = execute_tool(name, args)
                log.info("Tool resultado (%s): %d chars", name, len(result))
            except Exception as e:
                result = f"[red]erro: {e}[/red]"
                log.error("Tool erro (%s): %s", name, e)

        result = truncate_tool_result(result)

        messages.append({
            "role": "tool",
            "tool_call_id": name,
            "content": result
        })

        messages = compact_messages(client, model, messages)
