# Behavioral Evaluation Cases

This folder holds concise Agent evaluation scenarios for `writing-standards` v2.0.0. They test judgment calls that deterministic regex scripts (`scripts/writing_lint.py`) cannot fully grade alone.

## How to Run

1. Open a clean Agent session with `writing-standards` active.
2. Provide the prompt block from one scenario file.
3. Score the output against the binary pass/fail rubric in that file.
4. Confirm zero `HARD_ERROR` regressions using `writing-lint.ps1` (or `writing_lint.py`) when reviewing revised text.
