from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import shutil, os, time, stat, threading

from agent import run_agent
from tools import run_tests, run_doctest

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CASES_DIR = os.path.join(BASE_DIR, "eval_cases")
WORK_DIR = os.path.join(BASE_DIR, "eval_work")

DEMO_CASES = {
    "calculator_add": {"folder": "case_01_calculator_add", "test_type": "pytest"},
    "calculator_factorial": {"folder": "case_02_calculator_factorial", "test_type": "pytest"},
    "bubble_sort": {"folder": "case_03_bubble_sort", "test_type": "doctest", "target_file": "bubble_sort.py"},
}

run_lock = threading.Lock()


def force_remove_readonly(func, path, exc_info):
    os.chmod(path, stat.S_IWRITE)
    func(path)


def safe_rmtree(path):
    if os.path.exists(path):
        shutil.rmtree(path, onerror=force_remove_readonly)


@app.get("/demos")
def list_demos():
    return {"demos": list(DEMO_CASES.keys())}


@app.post("/run/{demo_id}")
def run_demo(demo_id: str):
    if demo_id not in DEMO_CASES:
        return {"error": "Unknown demo"}

    if not run_lock.acquire(blocking=False):
        return {"error": "Another demo is currently running. Please wait and try again."}

    try:
        case = DEMO_CASES[demo_id]
        broken_path = os.path.join(CASES_DIR, case["folder"], "broken")

        safe_rmtree(WORK_DIR)
        shutil.copytree(broken_path, WORK_DIR)

        start = time.time()
        if case["test_type"] == "pytest":
            task = (
                f"There's a repo at '{WORK_DIR}'. Read the relevant files, find the bugs, fix them, "
                "and verify with run_tests. Prefer str_replace_in_file for fixes. "
                "Once tests pass, commit using git_commit. Report what you found and fixed."
            )
        else:
            target = os.path.join(WORK_DIR, case["target_file"])
            task = (
                f"There's a repo at '{WORK_DIR}'. The tests are doctest-style. "
                f"First use list_dir, then run_doctest on '{target}'. "
                "Fix using str_replace_in_file. Once tests pass, commit using git_commit. "
                "Report what you found and fixed."
            )

        result = run_agent(task, max_steps=15)
        elapsed = round(time.time() - start, 1)

        if case["test_type"] == "pytest":
            final = run_tests(WORK_DIR)
        else:
            final = run_doctest(os.path.join(WORK_DIR, case["target_file"]))

        return {
            "demo_id": demo_id,
            "passed": final["passed"],
            "time_seconds": elapsed,
            "agent_summary": result,
        }
    except Exception as e:
        return {"error": f"Something went wrong running this demo: {str(e)}"}
    finally:
        run_lock.release()


app.mount("/", StaticFiles(directory="static", html=True), name="static")