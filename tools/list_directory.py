import os

DEFINITION = {
    "type": "function",
    "function": {
        "name": "list_directory",
        "description": "Lista o conteudo de um diretorio.",
        "parameters": {
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": "Caminho do diretorio (padrao: diretorio atual)"
                }
            },
            "required": []
        }
    }
}


def execute(path: str = ".") -> str:
    if not os.path.exists(path):
        return f"Erro: diretorio '{path}' nao encontrado."
    if not os.path.isdir(path):
        return f"Erro: '{path}' nao e um diretorio."

    entries = []
    for entry in sorted(os.listdir(path)):
        full = os.path.join(path, entry)
        suffix = "/" if os.path.isdir(full) else ""
        entries.append(f"{entry}{suffix}")

    return "\n".join(entries) if entries else "(diretorio vazio)"
