import requests
from rich.console import Console
from rich.table import Table
from prompt_toolkit import prompt as pt_prompt
from config import load_config

console = Console()


def list_available_models():
    cfg = load_config()
    api_url = cfg["ollama_url"].rstrip("/")
    try:
        response = requests.get(f"{api_url}/api/tags", timeout=5)
        response.raise_for_status()
        data = response.json()
        return data.get("models", [])
    except requests.ConnectionError:
        console.print("[red]Erro: Ollama nao esta rodando.[/red]")
        console.print("Inicie com: [bold]ollama serve[/bold]")
        return []
    except Exception as e:
        console.print(f"[red]Erro ao consultar modelos: {e}[/red]")
        return []


def format_size(size_bytes):
    for unit in ["B", "KB", "MB", "GB"]:
        if size_bytes < 1024:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.1f} TB"


def display_models(models):
    table = Table(title="Modelos Disponiveis no Ollama")
    table.add_column("#", style="bold cyan", width=4)
    table.add_column("Modelo", style="bold white")
    table.add_column("Tamanho", style="green")
    table.add_column("Modificado", style="yellow")

    for i, model in enumerate(models, 1):
        name = model.get("name", "desconhecido")
        size = format_size(model.get("size", 0))
        modified = model.get("modified_at", "")[:10]
        table.add_row(str(i), name, size, modified)

    console.print(table)


def pick_model():
    cfg = load_config()
    api_url = cfg["ollama_url"].rstrip("/")
    models = list_available_models()

    if not models:
        console.print("[red]Nenhum modelo encontrado. Instale um modelo com:[/red]")
        console.print("  [bold]ollama pull <nome-do-modelo>[/bold]")
        console.print("  Exemplos: ollama pull qwen2.5-coder, ollama pull llama3.1, ollama pull codellama")
        return None

    display_models(models)
    console.print()

    if len(models) == 1 and cfg["auto_select_single"]:
        chosen = models[0]["name"]
        console.print(f"Apenas um modelo disponivel. Usando: [bold green]{chosen}[/bold green]")
        return chosen

    while True:
        try:
            choice = pt_prompt("Escolha o modelo (numero ou nome): ").strip()

            if choice.isdigit():
                idx = int(choice) - 1
                if 0 <= idx < len(models):
                    chosen = models[idx]["name"]
                    console.print(f"Modelo selecionado: [bold green]{chosen}[/bold green]")
                    return chosen
                else:
                    console.print("[red]Numero invalido. Tente novamente.[/red]")
                    continue

            matches = [m["name"] for m in models if choice.lower() in m["name"].lower()]
            if len(matches) == 1:
                console.print(f"Modelo selecionado: [bold green]{matches[0]}[/bold green]")
                return matches[0]
            elif len(matches) > 1:
                console.print(f"[yellow]Multiplos modelos encontrados: {', '.join(matches)}[/yellow]")
                console.print("Seja mais especifico.")
            else:
                console.print("[red]Modelo nao encontrado. Tente novamente.[/red]")

        except (EOFError, KeyboardInterrupt):
            return None
