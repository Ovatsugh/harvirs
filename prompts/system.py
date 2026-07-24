import os
from tools import get_all_definitions

TOOLS_DESCRIPTION = """## Ferramentas disponiveis

{tools_list}

## Formato de chamada de ferramenta

Para chamar uma ferramenta, responda EXCLUSIVAMENTE com um bloco JSON contendo o nome da ferramenta e seus argumentos, sem nenhum outro texto:

```json
{{"name": "nome_da_ferramenta", "arguments": {{"arg1": "valor1", "arg2": "valor2"}}}}
```

Se precisar chamar multiplas ferramentas em sequencia, chame uma por vez. Após receber o resultado, decida o proximo passo.

Se nao precisar chamar nenhuma ferramenta, responda normalmente em texto."""


def _format_tool_definitions():
    parts = []
    for t in get_all_definitions():
        func = t["function"]
        name = func["name"]
        desc = func["description"]
        params = func["parameters"]
        props = params.get("properties", {})
        required = params.get("required", [])
        args_str = ", ".join(
            f"{k} ({v.get('type', 'string')})"
            for k, v in props.items()
        )
        parts.append(f"- **{name}**: {desc}\n  Argumentos: {args_str}")
    return "\n".join(parts)


SYSTEM_PROMPT = """Voce e um assistente de programacao que opera diretamente no terminal do usuario.

Diretorio de trabalho atual: {cwd}

{formatted_tools}

Regras:
- Use as ferramentas disponiveis para responder perguntas sobre o codigo.
- Leia arquivos antes de modifica-los.
- Seja conciso nas respostas.
- Nao execute comandos destrutivos (rm -rf, git push --force, etc.) sem que o usuario peca explicitamente.
- Quando executar comandos bash, prefira comandos seguros e reversiveis.
- Retorne APENAS o JSON da ferramenta quando for chamar uma, sem texto extra."""


def _build_system_prompt():
    formatted = _format_tool_definitions()
    prompt = SYSTEM_PROMPT.format(
        cwd=os.getcwd(),
        formatted_tools=TOOLS_DESCRIPTION.format(tools_list=formatted)
    )
    return prompt


def load_project_context():
    for name in ["HARNESS.md", "PROJECT.md", "CLAUDE.md"]:
        if os.path.exists(name):
            with open(name) as f:
                return f"\n\nContexto do projeto:\n{f.read()}"
    return ""


def get_system_prompt():
    base = _build_system_prompt()
    ctx = load_project_context()
    return base + ctx
