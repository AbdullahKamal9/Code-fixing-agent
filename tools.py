import os
import subprocess
import hashlib


def run_tests(repo_path: str) -> dict:
    result = subprocess.run(
        ["pytest", "-v"],
        cwd=repo_path,
        capture_output=True,
        text=True,
        timeout=30,
    )
    return {
        "passed": result.returncode == 0,
        "output": result.stdout + result.stderr,
    }


def run_doctest(file_path: str) -> dict:
    result = subprocess.run(
        ["python", "-m", "doctest", file_path, "-v"],
        capture_output=True,
        text=True,
        timeout=30,
    )
    output = result.stdout + result.stderr
    return {
        "passed": "Test passed" in output or ("failed" not in output.lower() and result.returncode == 0),
        "output": output,
    }


def git_commit(repo_path: str, message: str) -> str:
    init_check = subprocess.run(
        ["git", "rev-parse", "--is-inside-work-tree"],
        cwd=repo_path,
        capture_output=True,
        text=True,
    )
    if init_check.returncode != 0:
        subprocess.run(["git", "init"], cwd=repo_path, capture_output=True, text=True)
        subprocess.run(["git", "config", "user.email", "agent@local"], cwd=repo_path, capture_output=True, text=True)
        subprocess.run(["git", "config", "user.name", "CodeFixingAgent"], cwd=repo_path, capture_output=True, text=True)

    subprocess.run(["git", "add", "."], cwd=repo_path, capture_output=True, text=True)
    result = subprocess.run(
        ["git", "commit", "-m", message],
        cwd=repo_path,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        return f"Commit failed or nothing to commit: {result.stdout + result.stderr}"
    return f"Committed: {message}"


def str_replace_in_file(file_path: str, old_str: str, new_str: str) -> str:
    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()

    count = content.count(old_str)
    if count == 0:
        return f"Error: old_str not found in {file_path}"
    if count > 1:
        return f"Error: old_str appears {count} times in {file_path}, must be unique"

    new_content = content.replace(old_str, new_str)
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(new_content)

    return f"Replaced text in {file_path}"


def list_dir(path: str) -> list[str]:
    files = []
    for root, dirs, filenames in os.walk(path):
        for name in sorted(filenames):
            rel_path = os.path.relpath(os.path.join(root, name), path)
            files.append(rel_path.replace("\\", "/"))
    return files


def read_file(file_path: str) -> str:
    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()


def write_file(file_path: str, content: str) -> str:
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(content)
    return f"Wrote to {file_path}"


def get_test_file_hash(repo_path: str) -> str:
    with open(f"{repo_path}/test_calculator.py", "rb") as f:
        return hashlib.md5(f.read()).hexdigest()