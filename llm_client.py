from functools import cache
from openai import OpenAI
from config import load_config


@cache
def _get_cfg():
    return load_config()


def create_client():
    cfg = _get_cfg()
    base_url = cfg["ollama_url"].rstrip("/") + "/v1"
    return OpenAI(base_url=base_url, api_key=cfg["ollama_api_key"])


def _temperature():
    return _get_cfg()["temperature"]


def chat(client, model, messages):
    response = client.chat.completions.create(
        model=model, messages=messages, temperature=_temperature(),
    )
    msg = response.choices[0].message
    return {"role": "assistant", "content": msg.content}


def chat_stream(client, model, messages):
    stream = client.chat.completions.create(
        model=model, messages=messages, temperature=_temperature(), stream=True,
    )

    collected_content = ""
    for chunk in stream:
        delta = chunk.choices[0].delta
        if delta.content:
            collected_content += delta.content

    return {"role": "assistant", "content": collected_content}
