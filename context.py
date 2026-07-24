from config import load_config
from llm_client import chat

COMPACT_THRESHOLD = 30


def truncate_tool_result(result: str, max_chars: int = None) -> str:
    if max_chars is None:
        cfg = load_config()
        max_chars = cfg.get("max_tool_result_chars", 3000)
    if len(result) <= max_chars:
        return result
    half = max_chars // 2
    return result[:half] + f"\n\n... ({len(result) - max_chars} caracteres omitidos) ...\n\n" + result[-half:]


def compact_messages(client, model, messages):
    if len(messages) <= COMPACT_THRESHOLD:
        return messages

    system_msg = messages[0]
    recent = messages[-10:]
    old = messages[1:-10]

    summary_prompt = [
        {"role": "system", "content": "Resuma a conversa abaixo em um paragrafo conciso, mantendo decisoes importantes e contexto tecnico relevante."},
        {"role": "user", "content": str(old)}
    ]

    summary = chat(client, model, summary_prompt)

    compacted = [
        system_msg,
        {"role": "system", "content": f"Resumo da conversa anterior:\n{summary['content']}"},
        *recent
    ]

    return compacted
