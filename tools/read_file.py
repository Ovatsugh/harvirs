import os

DEFINITION = {
    "type": "function",
    "function": {
        "name": "read_file",
        "description": "Le o conteudo de um arquivo no caminho especificado.",
        "parameters": {
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "Caminho absoluto ou relativo do arquivo"
                }
            },
            "required": ["file_path"]
        }
    }
}


def execute(file_path: str) -> str:
    if not os.path.exists(file_path):
        return f"Erro: arquivo '{file_path}' nao encontrado."
    with open(file_path, "r") as f:
        return f.read()
