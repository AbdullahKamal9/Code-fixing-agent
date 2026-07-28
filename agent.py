import json

from openai import OpenAI
from dotenv import load_dotenv

from tools import (
    run_tests,
    run_doctest,
    list_dir,
    read_file,
    write_file,
    get_test_file_hash,
    git_commit,
    str_replace_in_file,
)

load_dotenv()
client = OpenAI()


tools = [
    {
        "type": "function",
        "function": {
            "name": "run_tests",
            "description": "Run pytest on a repo folder and get pass/fail results",
            "parameters": {
                "type": "object",
                "properties": {"repo_path": {"type": "string"}},
                "required": ["repo_path"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "run_doctest",
            "description": "Run doctests on a Python file and get pass/fail results",
            "parameters": {
                "type": "object",
                "properties": {"file_path": {"type": "string"}},
                "required": ["file_path"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "git_commit",
            "description": "Commit the current state of the repo with a descriptive message",
            "parameters": {
                "type": "object",
                "properties": {
                    "repo_path": {"type": "string"},
                    "message": {"type": "string"},
                },
                "required": ["repo_path", "message"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "str_replace_in_file",
            "description": "Perform a surgical text replacement in a file",
            "parameters": {
                "type": "object",
                "properties": {
                    "file_path": {"type": "string"},
                    "old_str": {"type": "string"},
                    "new_str": {"type": "string"},
                },
                "required": ["file_path", "old_str", "new_str"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_dir",
            "description": "List files under a directory so the agent can discover filenames",
            "parameters": {
                "type": "object",
                "properties": {"path": {"type": "string"}},
                "required": ["path"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "Read the contents of a file",
            "parameters": {
                "type": "object",
                "properties": {"file_path": {"type": "string"}},
                "required": ["file_path"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "write_file",
            "description": "Write or overwrite an entire file",
            "parameters": {
                "type": "object",
                "properties": {
                    "file_path": {"type": "string"},
                    "content": {"type": "string"},
                },
                "required": ["file_path", "content"],
            },
        },
    },
]

available_functions = {
    "run_tests": run_tests,
    "run_doctest": run_doctest,
    "git_commit": git_commit,
    "str_replace_in_file": str_replace_in_file,
    "list_dir": list_dir,
    "read_file": read_file,
    "write_file": write_file,
}


def run_agent(task: str, max_steps=10):
    messages = [{"role": "user", "content": task}]
    tool_call_history = []

    for step in range(max_steps):
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            tools=tools,
        )
        msg = response.choices[0].message
        messages.append(msg)

        if not msg.tool_calls:
            print("Agent finished:", msg.content)
            return msg.content

        for tool_call in msg.tool_calls:
            fn_name = tool_call.function.name
            fn_args = json.loads(tool_call.function.arguments)

            call_signature = (fn_name, json.dumps(fn_args, sort_keys=True))
            tool_call_history.append(call_signature)
            if tool_call_history.count(call_signature) >= 3:
                print(f"WARNING: identical call repeated 3+ times: {call_signature}")
                print("Agent appears stuck. Stopping.")
                return "STUCK: repeated identical action without progress"

            print(f"Step {step}: calling {fn_name}({fn_args})")
            result = available_functions[fn_name](**fn_args)

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": str(result),
            })

    print("Max steps reached without finishing.")
    return "INCOMPLETE: max steps reached"


if __name__ == "__main__":
    repo_path = "./real_repo"
    test_file = "./real_repo/bubble_sort.py"

    result = run_agent(
        f"There's a repo at '{repo_path}'. The tests are doctest-style. "
        f"First use list_dir to see what files exist, then run doctests on '{test_file}' "
        "using run_doctest. Read the relevant files, find the bug, fix it, and verify with run_doctest. "
        "Prefer str_replace_in_file for small fixes; only use write_file if you need to rewrite the whole file. "
        "When using str_replace_in_file, include enough surrounding context "
        "(e.g., the full line, or the line plus a nearby comment) so that old_str "
        "is guaranteed to be unique in the file. "
        "Once tests pass, commit the fix using git_commit with a clear, specific commit message "
        "describing the bug and the fix. Report what you found and fixed."
    )

    final_check = run_doctest(test_file)
    print("Independent final verification:", "PASSED" if final_check["passed"] else "FAILED")
    if not final_check["passed"]:
        print(final_check["output"])