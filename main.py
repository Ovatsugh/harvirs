#!/usr/bin/env python3
import os
import sys
import argparse
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from prompt_toolkit import PromptSession
from prompt_toolkit.history import FileHistory
from prompt_toolkit.document import Document
from prompt_toolkit.application import get_app
from llm_client import create_client
from agent import run_agent_loop
from prompts.system import get_system_prompt
from model_picker import pick_model, list_available_models, display_models
from tools import TOOL_MAP
from logger import setup_logging, get_logger
from session import save_session, list_sessions, load_session

HISTORY_PATH = os.path.expanduser("~/.harness/history.txt")

console = Console()

INTERNAL_COMMANDS = {
    "/clear": lambda msgs: [msgs[0]],
    "/help": lambda _: "Comandos: /clear, /cd <dir>, /model, /models, /tools, /pwd, /save, /load <id>, /sessions, /help, sair",
    "/tools": lambda _: "Tools ativas: " + ", ".join(TOOL_MAP.keys()),
    "/pwd": lambda _: os.getcwd(),
}


def update_system_prompt(messages):
    messages[0] = {"role": "system", "content": get_system_prompt()}


class PasteState:
    def __init__(self):
        self.prev_len = 0
        self.pending = None


_paste = PasteState()


def _watch_paste(buf):
    if _paste.pending is not None:
        return
    text = buf.text
    diff = len(text) - _paste.prev_len
    if diff > 0 and ("\n" in text or diff > 20):
        new_part = text[_paste.prev_len:]
        if "\n" in new_part or diff > 150:
            prefix = text[:_paste.prev_len]
            lines = new_part.count("\n") + 1
            _paste.pending = prefix + new_part
            buf.document = Document(f"{prefix}[pasted {lines} lines]")
    _paste.prev_len = len(text)


def display_user_input(cmd):
    is_paste = "\n" in cmd or len(cmd) > 150
    if is_paste:
        clean = cmd.rstrip("\n")
        lines = clean.count("\n") + 1 if clean else 1
        sys.stdout.write(f"\033[{lines}A\033[J")
        sys.stdout.flush()
        console.print(Panel(
            f"[dim]... {len(cmd)} chars, {lines} linhas ...[/dim]",
            border_style="bold blue",
            title="[bold blue]pasted[/bold blue]",
            title_align="left",
        ))
    else:
        console.print(f"[bold cyan]voce>[/bold cyan] {cmd}")


def main():
    parser = argparse.ArgumentParser(description="Harvis CLI — modelo local via Ollama")
    parser.add_argument("dir", nargs="?", default=None,
                        help="Diretorio de trabalho (padrao: diretorio atual)")
    parser.add_argument("-v", "--verbose", action="store_true",
                        help="Logs detalhados no console")
    args = parser.parse_args()

    setup_logging(verbose=args.verbose)
    log = get_logger("main")
    log.info("Harvis iniciado em %s", os.getcwd())

    if args.dir:
        target = os.path.abspath(args.dir)
        if not os.path.isdir(target):
            console.print(f"[red]Erro: diretorio '{args.dir}' nao encontrado.[/red]")
            sys.exit(1)
        os.chdir(target)

    cwd = os.getcwd()
    console.print(f"[bold]Harvis CLI[/bold] — modelo local via Ollama")
    console.print(f"[dim]{cwd}[/dim]\n")

    model = pick_model()
    if not model:
        console.print("[red]Nenhum modelo selecionado. Encerrando.[/red]")
        return

    console.print()
    client = create_client()
    messages = [{"role": "system", "content": get_system_prompt()}]
    os.makedirs(os.path.expanduser("~/.harness"), exist_ok=True)
    history = FileHistory(HISTORY_PATH)

    session = PromptSession(history=history)

    buf = session.app.current_buffer if hasattr(session, 'app') else None

    console.print(f"Usando modelo: [bold green]{model}[/bold green]")
    console.print("[dim]Dica: cole codigo que aparece como [pasted N lines][/dim]")
    console.print("Digite 'sair' para encerrar. '/help' para comandos.\n")

    _handler_added = False

    while True:
        _paste.prev_len = 0
        _paste.pending = None

        def on_pre_run():
            nonlocal _handler_added
            buf = get_app().current_buffer
            _paste.prev_len = len(buf.text)
            _paste.pending = None
            if not _handler_added:
                buf.on_text_changed += _watch_paste
                _handler_added = True

        try:
            user_input = session.prompt(
                f"[{os.path.basename(os.getcwd())}] voce> ",
                pre_run=on_pre_run,
            )
        except (EOFError, KeyboardInterrupt):
            break

        if _paste.pending is not None:
            cmd = _paste.pending
        else:
            cmd = user_input.strip()

        if cmd.lower() in ("sair", "exit", "quit"):
            break

        if cmd == "/model":
            new_model = pick_model()
            if new_model:
                model = new_model
                console.print(f"Modelo trocado para: [bold green]{model}[/bold green]\n")
            continue

        if cmd == "/save":
            sid = save_session(messages)
            console.print(f"[green]Sessao salva: {sid}[/green]")
            continue

        if cmd.startswith("/load "):
            sid = cmd[6:].strip()
            try:
                loaded = load_session(sid)
                messages = loaded
                console.print(f"[green]Sessao carregada: {sid} ({len(loaded)} msgs)[/green]")
            except Exception as e:
                console.print(f"[red]Erro ao carregar sessao: {e}[/red]")
            continue

        if cmd == "/sessions":
            sessions = list_sessions()
            if sessions:
                console.print("[bold]Sessoes disponiveis:[/bold]")
                for s in sessions[:20]:
                    console.print(f"  [dim]{s}[/dim]")
            else:
                console.print("[dim]Nenhuma sessao salva.[/dim]")
            continue

        if cmd == "/models":
            display_models(list_available_models())
            continue

        if cmd.startswith("/cd "):
            new_dir = cmd[4:].strip()
            target = os.path.abspath(os.path.expanduser(new_dir))
            if not os.path.isdir(target):
                console.print(f"[red]Erro: diretorio '{new_dir}' nao encontrado.[/red]")
            else:
                os.chdir(target)
                update_system_prompt(messages)
                console.print(f"[green]Diretorio alterado para: {target}[/green]")
            continue

        if cmd in INTERNAL_COMMANDS:
            result = INTERNAL_COMMANDS[cmd](messages)
            if cmd == "/clear":
                messages = result
                update_system_prompt(messages)
            if isinstance(result, str):
                console.print(result)
            continue

        if not cmd:
            continue

        if _paste.pending is None:
            display_user_input(cmd)

        messages.append({"role": "user", "content": cmd})

        response_text = run_agent_loop(client, model, messages)

        if response_text:
            console.print(Markdown(response_text))
            console.print()


if __name__ == "__main__":
    main()
