import subprocess
import re
import threading
import time
from rich.console import Console

console = Console()

ANSI_PATTERN = re.compile(r'\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])')


def _strip_ansi(text):
    return ANSI_PATTERN.sub("", text)


DEFINITION = {
    "type": "function",
    "function": {
        "name": "run_bash",
        "description": "Executa um comando bash e retorna stdout e stderr.",
        "parameters": {
            "type": "object",
            "properties": {
                "command": {
                    "type": "string",
                    "description": "Comando bash a ser executado"
                }
            },
            "required": ["command"]
        }
    }
}


def _spinner(stop):
    chars = "⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏"
    while not stop():
        for s in chars:
            if stop():
                break
            console.print(f"  [yellow]{s}[/yellow] Executando...", end="\r")
            time.sleep(0.1)
    console.print(" " * 40, end="\r")


def execute(command: str, timeout: int = 300) -> str:
    stop_spinner = False
    spinner_thread = threading.Thread(target=_spinner, args=(lambda: stop_spinner,), daemon=True)
    spinner_thread.start()

    try:
        result = subprocess.run(
            command, shell=True, capture_output=True, text=True, timeout=timeout
        )
        stop_spinner = True
        spinner_thread.join(timeout=1)

        output = ""
        if result.stdout:
            output += result.stdout
        if result.stderr:
            output += f"\nSTDERR:\n{result.stderr}"
        if result.returncode != 0:
            output += f"\n(exit code: {result.returncode})"

        stripped = _strip_ansi(output)
        return stripped or "(sem saida)"
    except subprocess.TimeoutExpired:
        stop_spinner = True
        spinner_thread.join(timeout=1)
        return f"Erro: comando excedeu o timeout de {timeout} segundos."
