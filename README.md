# Autonomous Code-Fixing Agent

An AI agent that finds, diagnoses, and fixes bugs in Python codebases autonomously — using tool calling, iterative reasoning, and independent self-verification. Built to understand agentic AI systems from first principles, not by wrapping an existing framework.

## What it does

Given a repository with failing tests, the agent:
1. Explores the repo structure to find relevant files
2. Runs the existing test suite to identify failures
3. Reads the failing code and reasons about the root cause
4. Applies a targeted fix
5. Re-runs tests to verify the fix actually works
6. Commits the change to git with a descriptive message
7. Reports what it found and fixed

All verification is independent of the agent's own self-report — every claimed fix is checked by re-running the test suite outside the agent's control, not by trusting its summary text.

## Why this isn't a toy demo

**It fixes real, unfamiliar code.** Tested against a bug planted in `bubble_sort.py` from [TheAlgorithms/Python](https://github.com/TheAlgorithms/Python) — a file the agent had never seen, with two similarly-named functions (`bubble_sort_iterative` and `bubble_sort_recursive`). The agent correctly scoped its fix to only the broken function.

**It has bounded, safe behavior**, not just a happy path:
- Stuck-loop detection: if the agent repeats an identical tool call 3+ times, it stops and reports it's stuck instead of burning steps
- Max-step ceiling with graceful "incomplete" reporting instead of silent failure
- A test-file hash check to catch the failure mode where an agent "fixes" a bug by weakening the test instead of the code

**It caught and fixed its own bug.** Early versions used a "rewrite the whole file" approach for every edit. This caused a real corruption incident: while retyping an entire 90-line file to fix one comparison operator, the model introduced multiple accidental typos in unrelated parts of the file (a stray character in a docstring, missing spaces in import statements), silently breaking a previously-working function. The independent verification step caught this even though the agent's own summary claimed the unrelated failure was "unrelated to the changes I made" — which was incorrect.

**Fix:** replaced the rewrite-everything tool with a surgical `str_replace_in_file` tool that only modifies the exact text specified, leaving the rest of the file untouched. Re-tested against the same file — same bug, correctly fixed, zero corruption, verified independently.

## Automated evaluation harness

Rather than relying on manual spot-checks, an evaluation harness runs the agent against a fixed set of test cases with known ground truth, and reports results automatically:

Case 4 is a deliberately impossible case (1-step limit) used to confirm the harness correctly detects and reports incomplete runs rather than false-positiving a pass.

## Architecture

- **Model:** OpenAI `gpt-4o-mini` via function/tool calling
- **Tools available to the agent:**
  - `list_dir` — discover files in a repo
  - `read_file` — read file contents
  - `str_replace_in_file` — targeted, safe text replacement (preferred for fixes)
  - `write_file` — full file rewrite (fallback only)
  - `run_tests` — pytest execution
  - `run_doctest` — doctest execution
  - `git_commit` — auto-init and commit with a descriptive message
- **Safety mechanisms:** stuck-loop detection, max-step bounding, independent post-hoc verification, test-file integrity checking

## Tech stack

Python, OpenAI API (function calling), pytest, git, subprocess-based sandboxless execution (Docker sandboxing planned as a hardening phase for untrusted code)

## Status / Roadmap

- [x] Core agent loop with tool calling
- [x] Safety bounding (stuck detection, max steps)
- [x] Real open-source repo testing
- [x] Automated evaluation harness
- [x] Git integration
- [ ] FastAPI service wrapper
- [ ] Docker sandboxing for untrusted code execution
- [ ] Deployment (DigitalOcean)

## What I learned

Building this surfaced a concrete lesson about agent reliability: an agent's own explanation of what it did cannot be trusted as proof of what it actually did. The corruption incident above only became visible because verification was independent of the agent's self-report — a design principle that carried through the rest of the build (git commits, test verification, evaluation scoring all check ground truth, not agent claims).
