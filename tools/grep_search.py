import subprocess

DEFINITION = {
    "type": "function",
    "function": {
        "name": "grep_search",
        "description": "Busca por um padrao regex em arquivos dentro de um diretorio.",
        "parameters": {
            "type": "object",
            "properties": {
                "pattern": {"type": "string", "description": "Padrao regex para buscar"},
                "path": {"type": "string", "description": "Diretorio onde buscar (padrao: diretorio atual)"},
                "include": {"type": "string", "description": "Filtro de extensao (ex: '*.py')"}
            },
            "required": ["pattern"]
        }
    }
}


def execute(pattern: str, path: str = ".", include: str = None) -> str:
    cmd = ["grep", "-rn", "--color=never", pattern, path]
    if include:
        cmd.extend(["--include", include])

    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
        output = result.stdout
        if not output:
            return "Nenhum resultado encontrado."
        lines = output.strip().split("\n")
        if len(lines) > 50:
            return "\n".join(lines[:50]) + f"\n... ({len(lines) - 50} resultados omitidos)"
        return output
    except subprocess.TimeoutExpired:
        return "Erro: busca excedeu o timeout de 15 segundos."
