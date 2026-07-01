#!/bin/bash
# Language-agnostic harness interface for Node/JS validation
FILE_PATH=$1

if [ -z "$FILE_PATH" ]; then
    echo "Usage: $0 <file_path>" >&2
    exit 1
fi

echo "[Harness] Running Node Validation on $FILE_PATH"

# Check if eslint is installed globally or locally
if command -v eslint &> /dev/null; then
    eslint "$FILE_PATH"
    ESLINT_EXIT=$?
    
    if [ $ESLINT_EXIT -ne 0 ]; then
        echo "[Harness] ESLint failed." >&2
        exit 1
    fi
else
    echo "[Harness] Warning: eslint not found, skipping linting."
fi

# We could add Jest or other JS tests here in the future

echo "[Harness] Node Validation Passed."
exit 0
