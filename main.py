#!/usr/bin/env python3
import os
import sys
import shutil
import argparse
from rich.console import Console
from rich.markdown import Markdown
from rich.table import Table
from prompt_toolkit import PromptSession
from prompt_toolkit.history import FileHistory
from prompt_toolkit.document import Document
from prompt_toolkit.application import get_app
from prompt_toolkit.completion import Completer, Completion
from prompt_toolkit.styles import Style as PtStyle
from prompt_toolkit.formatted_text import FormattedText
from llm_client import create_client
from agent import run_agent_loop
from prompts.system import get_system_prompt
from model_picker import pick_model, list_available_models, display_models
from tools import TOOL_MAP
from logger import setup_logging, get_logger
from session import save_session, list_sessions, load_session

HISTORY_PATH = os.path.expanduser("~/.harness/history.txt")

console = Console()

COMMANDS = [
    ("/clear", "limpa o historico"),
    ("/cd <dir>", "muda de diretorio"),
    ("/model", "troca o modelo"),
    ("/models", "lista modelos disponiveis"),
    ("/tools", "mostra ferramentas ativas"),
    ("/pwd", "diretorio atual"),
    ("/save", "salva a sessao"),
    ("/load <id>", "carrega uma sessao"),
    ("/sessions", "lista sessoes salvas"),
    ("/help", "mostra esta ajuda"),
]


class CommandCompleter(Completer):
    def get_completions(self, document, complete_event):
        text = document.text_before_cursor
        if text.startswith("/"):
            for cmd, desc in COMMANDS:
                if cmd.split()[0].startswith(text):
                    display = f"{cmd}  {desc}"
                    yield Completion(display, start_position=-len(text))


INTERNAL_COMMANDS = {
    "/clear": lambda msgs: [msgs[0]],
    "/help": lambda _: Table.grid(padding=(0, 2)),
    "/tools": lambda _: "tools: " + ", ".join(TOOL_MAP.keys()),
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


def main():
    parser = argparse.ArgumentParser(description="Harvis CLI")
    parser.add_argument("dir", nargs="?", default=None)
    parser.add_argument("-v", "--verbose", action="store_true")
    args = parser.parse_args()

    if args.dir:
        target = os.path.abspath(args.dir)
        if not os.path.isdir(target):
            console.print(f"[red]erro: diretorio '{args.dir}' nao encontrado[/red]")
            sys.exit(1)
        os.chdir(target)

    setup_logging(verbose=args.verbose)
    log = get_logger("main")
    log.info("Harvis iniciado em %s", os.getcwd())

    model = pick_model()
    if not model:
        console.print("[red]nenhum modelo selecionado[/red]")
        return

    client = create_client()
    messages = [{"role": "system", "content": get_system_prompt()}]
    os.makedirs(os.path.expanduser("~/.harness"), exist_ok=True)
    history = FileHistory(HISTORY_PATH)

    pt_style = PtStyle.from_dict({
        'bottom-toolbar': 'bg:#1a1a2e #888888',
        'placeholder': '#666666',
    })
    session = PromptSession(
        history=history,
        completer=CommandCompleter(),
        complete_while_typing=True,
        style=pt_style,
    )

    dirname = os.path.basename(os.getcwd())
    console.print(f"[bold]harvis[/bold] · [dim]{model}[/dim] · [italic]{dirname}[/italic]")
    console.print()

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

        dirname = os.path.basename(os.getcwd())
        cols = shutil.get_terminal_size().columns

        console.print(f"[dim]╭{'─' * (cols - 2)}╮[/dim]")

        try:
            user_input = session.prompt(
                FormattedText([
                    ('#555555', '│ '),
                    ('bold #00aaff', '❯ '),
                ]),
                rprompt=FormattedText([('#555555', '│')]),
                bottom_toolbar=lambda: f' {model} · {dirname}',
                placeholder=FormattedText([('#666666', 'Escreva sua mensagem...')]),
                pre_run=on_pre_run,
            )
        except (EOFError, KeyboardInterrupt):
            console.print(f"[dim]╰{'─' * (cols - 2)}╯[/dim]")
            break

        console.print(f"[dim]╰{'─' * (cols - 2)}╯[/dim]")

        cmd, was_pasted = (_paste.pending, True) if _paste.pending is not None else (user_input.strip(), False)

        if cmd.lower() in ("sair", "exit", "quit"):
            break

        if cmd == "/model":
            new_model = pick_model()
            if new_model:
                model = new_model
                dirname = os.path.basename(os.getcwd())
                console.print(f"[dim]modelo: {model}[/dim]")
            continue

        if cmd == "/models":
            display_models(list_available_models())
            continue

        if cmd == "/save":
            sid = save_session(messages)
            console.print(f"[dim]sessao salva: {sid}[/dim]")
            continue

        if cmd.startswith("/load "):
            sid = cmd[6:].strip()
            try:
                loaded = load_session(sid)
                messages = loaded
                console.print(f"[dim]sessao carregada: {sid} ({len(loaded)} msgs)[/dim]")
            except Exception as e:
                console.print(f"[red]erro: {e}[/red]")
            continue

        if cmd == "/sessions":
            sessions = list_sessions()
            if sessions:
                for s in sessions[:20]:
                    console.print(f"  [dim]{s}[/dim]")
            else:
                console.print("[dim]nenhuma sessao salva[/dim]")
            continue

        if cmd.startswith("/cd "):
            new_dir = cmd[4:].strip()
            target = os.path.abspath(os.path.expanduser(new_dir))
            if not os.path.isdir(target):
                console.print(f"[red]erro: diretorio '{new_dir}' nao encontrado[/red]")
            else:
                os.chdir(target)
                update_system_prompt(messages)
                console.print(f"[dim]cd {target}[/dim]")
            continue

        if cmd in INTERNAL_COMMANDS:
            result = INTERNAL_COMMANDS[cmd](messages)
            if cmd == "/clear":
                messages = result
                update_system_prompt(messages)
            if isinstance(result, str):
                console.print(f"[dim]{result}[/dim]")
            continue

        if not cmd:
            continue

        messages.append({"role": "user", "content": cmd})

        response_text, elapsed = run_agent_loop(client, model, messages)

        if response_text:
            tps = len(response_text) / elapsed if elapsed > 0 else 0
            console.print(Markdown(response_text))
            console.print(f"[dim]{len(response_text)} chars · {tps:.0f} tps · {elapsed:.1f}s[/dim]")
            console.print()


if __name__ == "__main__":
    main()
