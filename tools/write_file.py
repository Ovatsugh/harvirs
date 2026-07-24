import os

DEFINITION = {
    "type": "function",
    "function": {
        "name": "write_file",
        "description": "Escreve conteudo em um arquivo. Cria o arquivo se nao existir.",
        "parameters": {
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "Caminho do arquivo"
                },
                "content": {
                    "type": "string",
                    "description": "Conteudo a ser escrito"
                }
            },
            "required": ["file_path", "content"]
        }
    }
}


def execute(file_path: str, content: str) -> str:
    os.makedirs(os.path.dirname(file_path) or ".", exist_ok=True)
    with open(file_path, "w") as f:
        f.write(content)
    return f"Arquivo '{file_path}' escrito com sucesso."
