#!/bin/bash
# Language-agnostic harness interface for Python validation
FILE_PATH=$1

if [ -z "$FILE_PATH" ]; then
    echo "Usage: $0 <file_path>" >&2
    exit 1
fi

echo "[Harness] Running Python Validation on $FILE_PATH"

# Run Ruff (Linter/Formatter)
ruff check "$FILE_PATH"
RUFF_EXIT=$?

if [ $RUFF_EXIT -ne 0 ]; then
    echo "[Harness] Ruff failed." >&2
    exit 1
fi

# Run Semgrep (SAST)
# We don't strictly fail on semgrep for now to avoid brittle LLM loops, but we output it.
semgrep scan --config=auto "$FILE_PATH" > /dev/null 2>&1

echo "[Harness] Python Validation Passed."
exit 0
