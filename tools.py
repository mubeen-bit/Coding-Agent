from pathlib import Path
import subprocess

PROJECT_ROOT = Path(__file__).resolve().parent


def read_file(path):
    file_path = (PROJECT_ROOT / path).resolve()

    if not file_path.is_relative_to(PROJECT_ROOT):
        return "Error: Cannot access files outside the project."

    if file_path.name == ".env":
        return "Error: Cannot access secret files."

    try:
        return file_path.read_text(encoding="utf-8")
    except Exception as e:
        return f"Error: {e}"

def bash(command):
    try:
        result = subprocess.run(
            ["bash", "-c", command],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
            timeout=30
        )

        return (
            f"Exit code: {result.returncode}\n"
            f"Output:\n{result.stdout}\n"
            f"Errors:\n{result.stderr}"
        )

    except subprocess.TimeoutExpired:
        return "Error: Command timed out after 30 seconds."

    except Exception as e:
        return f"Error: {e}"

def write_file(path, content):
    file_path = (PROJECT_ROOT / path).resolve()

    if not file_path.is_relative_to(PROJECT_ROOT):
        return "Error: Cannot write outside the project."

    if file_path.name == ".env" or ".git" in file_path.parts:
        return "Error: Protected file."

    try:
        file_path.parent.mkdir(parents=True, exist_ok=True)

        file_path.write_text(content, encoding="utf-8")

        return f"Successfully wrote {path}"

    except Exception as e:
        return f"Error: {e}"

def list_files(path="."):
    folder = (PROJECT_ROOT / path).resolve()

    if not folder.is_relative_to(PROJECT_ROOT):
        return "Error: Cannot access outside the project."

    try:
        files = []

        for item in sorted(folder.iterdir()):

            if item.name.startswith("."):
                continue

            if item.is_dir():
                files.append(item.name + "/")
            else:
                files.append(item.name)

        return "\n".join(files)

    except Exception as e:
        return f"Error: {e}"

    


TOOLS = [
    {
        "type": "function",
        "name": "read_file",
        "description": "Read the contents of a file inside the project.",
        "parameters": {
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": "Relative path to the file"
                }
            },
            "required": ["path"],
            "additionalProperties": False
        },
        "strict": True
    }
]

TOOLS.extend([
    {
        "type": "function",
        "name": "write_file",
        "description": "Create or overwrite a file in the project.",
        "parameters": {
            "type": "object",
            "properties": {
                "path": {"type": "string"},
                "content": {"type": "string"}
            },
            "required": ["path", "content"],
            "additionalProperties": False
        },
        "strict": True
    },
    {
        "type": "function",
        "name": "list_files",
        "description": "List files and folders in a directory.",
        "parameters": {
            "type": "object",
            "properties": {
                "path": {"type": "string"}
            },
            "required": ["path"],
            "additionalProperties": False
        },
        "strict": True
    }
])
TOOLS.append({
    "type": "function",
    "name": "bash",
    "description": (
        "Execute a Bash command to run code, tests, "
        "install dependencies or inspect the project."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "command": {
                "type": "string",
                "description": "The Bash command to execute"
            }
        },
        "required": ["command"],
        "additionalProperties": False
    },
    "strict": True
})

# not in TOOLS: only the main agent gets it, so phases can't nest
PHASES_TOOL = {
    "type": "function",
    "name": "run_phases",
    "description": (
        "Carry out a plan that has phases. Use only when the user asks to "
        "execute one. Pass the full plan text; if it is in a file, read it first."
    ),
    "parameters": {
        "type": "object",
        "properties": {"task": {"type": "string"}},
        "required": ["task"],
        "additionalProperties": False
    },
    "strict": True
}

TOOL_REGISTRY = {
    "read_file": read_file,
    "write_file": write_file,
    "list_files": list_files,
    "bash": bash
}