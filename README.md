# Harvis CLI

Agente de programacao local para terminal, usando modelos via Ollama.

## Requisitos

- Python 3.9+
- [Ollama](https://ollama.ai) instalado e rodando (`ollama serve`)
- Pelo menos um modelo instalado (`ollama pull qwen2.5-coder`)

## Instalacao

```bash
git clone git@github.com:Ovatsugh/harvirs.git
cd harvirs
pip install -r requirements.txt
```

## Uso

```bash
# rodar no diretorio atual
python main.py

# rodar em outro diretorio
python main.py /caminho/do/projeto

# ou usar o script
./harness /caminho/do/projeto

# modo verbose (logs no console)
python main.py -v
```

## Comandos internos

| Comando | Descricao |
|---|---|
| `/clear` | Limpa historico da conversa |
| `/cd <dir>` | Muda o diretorio de trabalho |
| `/model` | Troca o modelo |
| `/models` | Lista modelos disponiveis |
| `/tools` | Lista ferramentas ativas |
| `/pwd` | Mostra diretorio atual |
| `/save` | Salva sessao atual |
| `/load <id>` | Carrega sessao salva |
| `/sessions` | Lista sessoes salvas |
| `sair` | Encerra o programa |

## Ferramentas do agente

- **read_file** — le conteudo de arquivos
- **write_file** — cria ou sobrescreve arquivos
- **edit_file** — substituicao cirurgica (find/replace)
- **run_bash** — executa comandos no terminal
- **grep_search** — busca por regex em arquivos
- **glob_search** — busca arquivos por padrao de nome
- **list_directory** — lista conteudo de diretorio

## Configuracao

Arquivo opcional em `~/.harness/config.yaml`:

```yaml
ollama_url: http://localhost:11434
temperature: 0.1
max_context_messages: 50
max_tool_result_chars: 3000
dangerous_commands_require_approval: true
```

## Contexto de projeto

Coloque um arquivo `HARNESS.md`, `PROJECT.md` ou `CLAUDE.md` na raiz do seu projeto para fornecer contexto ao agente automaticamente.
