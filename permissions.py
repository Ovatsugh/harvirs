import os
import re
from prompt_toolkit import prompt as pt_prompt
from rich.console import Console

console = Console()

DANGEROUS_PATTERNS = [
    r"rm\s+(-rf?|--recursive)",
    r"git\s+push\s+--force",
    r"git\s+reset\s+--hard",
    r"drop\s+table",
    r"truncate\s+table",
    r"mkfs\.",
    r"dd\s+if=",
    r">\s*/dev/",
    r"chmod\s+777",
    r"sudo\s+rm",
]


def is_dangerous(command: str) -> bool:
    for pattern in DANGEROUS_PATTERNS:
        if re.search(pattern, command, re.IGNORECASE):
            return True
    return False


def _confirm(prompt_text: str, default_yes: bool = True) -> bool:
    hint = "[Enter] continuar · [n] cancelar" if default_yes else "[s] sim · [n] nao"
    try:
        resp = pt_prompt(f"  {prompt_text} ({hint}): ").strip().lower()
    except (EOFError, KeyboardInterrupt):
        return False
    if not resp:
        return default_yes
    return resp in ("s", "sim", "y", "yes")


def ask_permission(tool_name: str, args: dict) -> bool:
    if tool_name == "run_bash":
        command = args.get("command", "")
        warning = ""
        if is_dangerous(command):
            warning = " [red](potencialmente perigoso)[/red]"
        console.print(f"  [yellow]>>[/yellow] Executar comando{warning}:")
        console.print(f"    [dim]$ {command[:200]}[/dim]")
        return _confirm("Permitir execucao?")

    if tool_name == "write_file":
        file_path = args.get("file_path", "")
        exists = os.path.exists(file_path)
        if exists:
            console.print(f"  [yellow]>>[/yellow] Arquivo existente sera sobrescrito:")
            console.print(f"    [dim]{file_path}[/dim]")
            return _confirm("Sobrescrever?", default_yes=False)

    return True
