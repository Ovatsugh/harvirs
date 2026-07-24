DEFINITION = {
    "type": "function",
    "function": {
        "name": "edit_file",
        "description": "Substitui uma string exata por outra dentro de um arquivo existente.",
        "parameters": {
            "type": "object",
            "properties": {
                "file_path": {"type": "string", "description": "Caminho do arquivo"},
                "old_string": {"type": "string", "description": "Texto exato a ser substituido"},
                "new_string": {"type": "string", "description": "Texto substituto"}
            },
            "required": ["file_path", "old_string", "new_string"]
        }
    }
}


def execute(file_path: str, old_string: str, new_string: str) -> str:
    with open(file_path, "r") as f:
        content = f.read()

    if old_string not in content:
        return f"Erro: string nao encontrada no arquivo '{file_path}'."

    count = content.count(old_string)
    if count > 1:
        return f"Erro: string encontrada {count} vezes. Forneca mais contexto para tornar unica."

    new_content = content.replace(old_string, new_string, 1)
    with open(file_path, "w") as f:
        f.write(new_content)

    return f"Arquivo '{file_path}' editado com sucesso."
