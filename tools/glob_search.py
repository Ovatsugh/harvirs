import glob as glob_module

DEFINITION = {
    "type": "function",
    "function": {
        "name": "glob_search",
        "description": "Busca arquivos por padrao de nome (ex: '**/*.py').",
        "parameters": {
            "type": "object",
            "properties": {
                "pattern": {"type": "string", "description": "Padrao glob para buscar (ex: '**/*.py')"},
                "path": {"type": "string", "description": "Diretorio raiz da busca (padrao: diretorio atual)"}
            },
            "required": ["pattern"]
        }
    }
}


def execute(pattern: str, path: str = ".") -> str:
    full_pattern = f"{path.rstrip('/')}/{pattern.lstrip('/')}"
    matches = glob_module.glob(full_pattern, recursive=True)
    if not matches:
        return "Nenhum arquivo encontrado."
    matches.sort()
    if len(matches) > 100:
        return "\n".join(matches[:100]) + f"\n... ({len(matches) - 100} resultados omitidos)"
    return "\n".join(matches)
