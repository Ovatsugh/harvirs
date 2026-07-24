import os
import yaml

CONFIG_DIR = os.path.expanduser("~/.harness")
CONFIG_PATH = os.path.join(CONFIG_DIR, "config.yaml")

DEFAULT_CONFIG = {
    "ollama_url": "http://localhost:11434",
    "ollama_api_key": "ollama",
    "default_model": None,
    "auto_select_single": True,
    "temperature": 0.1,
    "max_context_messages": 50,
    "max_tool_result_chars": 3000,
    "dangerous_commands_require_approval": True,
    "tools": [
        "read_file", "write_file", "edit_file", "run_bash",
        "grep_search", "glob_search", "list_directory",
    ],
}


def load_config():
    if not os.path.exists(CONFIG_PATH):
        return dict(DEFAULT_CONFIG)
    with open(CONFIG_PATH) as f:
        user_config = yaml.safe_load(f) or {}
    merged = dict(DEFAULT_CONFIG)
    merged.update(user_config)
    return merged


def save_config(cfg):
    os.makedirs(CONFIG_DIR, exist_ok=True)
    with open(CONFIG_PATH, "w") as f:
        yaml.dump(cfg, f, default_flow_style=False)
