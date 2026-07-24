from tools import read_file, write_file, edit_file, run_bash, grep_search, glob_search, list_directory

TOOL_MAP = {
    "read_file": read_file,
    "write_file": write_file,
    "edit_file": edit_file,
    "run_bash": run_bash,
    "grep_search": grep_search,
    "glob_search": glob_search,
    "list_directory": list_directory,
}


def get_all_definitions():
    return [mod.DEFINITION for mod in TOOL_MAP.values()]


def execute_tool(name: str, arguments: dict) -> str:
    if name not in TOOL_MAP:
        return f"Erro: tool '{name}' nao encontrada."
    return TOOL_MAP[name].execute(**arguments)
