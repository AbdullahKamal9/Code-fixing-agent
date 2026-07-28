import os
import shutil
import time

from agent import run_agent
from tools import run_tests, run_doctest

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CASES_DIR = os.path.join(BASE_DIR, "eval_cases")
WORK_DIR = os.path.join(BASE_DIR, "eval_work")

cases = [
    {
        "name": "case_01_calculator_add",
        "test_type": "pytest",
    },
    {
        "name": "case_02_calculator_factorial",
        "test_type": "pytest",
    },
    {
        "name": "case_03_bubble_sort",
        "test_type": "doctest",
        "target_file": "bubble_sort.py",
    },
    {
        "name": "case_01_calculator_add",
        "test_type": "pytest",
        "max_steps": 1,
        "display_name": "case_04_forced_incomplete",
    },
]


def reset_work_dir(case_name):
    if os.path.exists(WORK_DIR):
        shutil.rmtree(WORK_DIR)
    broken_path = os.path.join(CASES_DIR, case_name, "broken")
    shutil.copytree(broken_path, WORK_DIR)


def run_one_case(case):
    label = case.get("display_name", case["name"])
    print(f"\n{'=' * 50}\nRunning: {label}\n{'=' * 50}")
    reset_work_dir(case["name"])

    start_time = time.time()

    if case["test_type"] == "pytest":
        task = (
            f"There's a repo at '{WORK_DIR}'. "
            "Read the relevant files, find the bugs, fix them, and verify with run_tests. "
            "Report what you found and fixed."
        )
    else:
        task = (
            f"There's a repo at '{WORK_DIR}'. The tests are doctest-style. "
            f"First use list_dir to see what files exist, then run doctests on "
            f"'{os.path.join(WORK_DIR, case['target_file'])}' using run_doctest. "
            "Read the relevant files, find the bug, fix it, and verify with run_doctest. "
            "Report what you found and fixed."
        )

    result = run_agent(task, max_steps=case.get("max_steps", 15))
    elapsed = time.time() - start_time
    stuck = isinstance(result, str) and result.startswith("STUCK")
    incomplete = isinstance(result, str) and result.startswith("INCOMPLETE")

    if case["test_type"] == "pytest":
        final = run_tests(WORK_DIR)
    else:
        final = run_doctest(os.path.join(WORK_DIR, case["target_file"]))

    return {
        "name": case.get("display_name", case["name"]),
        "passed": final["passed"],
        "stuck": stuck,
        "incomplete": incomplete,
        "time_seconds": round(elapsed, 1),
        "raw_output": final["output"] if not final["passed"] else None,
    }


def main():
    results = [run_one_case(case) for case in cases]

    print(f"\n\n{'=' * 50}\nSCORECARD\n{'=' * 50}")
    passed_count = sum(1 for r in results if r["passed"])
    print(f"Passed: {passed_count}/{len(results)}\n")

    for r in results:
        status = "PASS" if r["passed"] else ("STUCK" if r["stuck"] else "INCOMPLETE" if r["incomplete"] else "FAIL")
        print(f"{status} | {r['name']} | {r['time_seconds']}s")

    print("\n--- Failures in detail ---")
    for r in results:
        if not r["passed"]:
            print(f"\n{r['name']}:")
            print(r["raw_output"][:500] if r["raw_output"] else "")


if __name__ == "__main__":
    main()