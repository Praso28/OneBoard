import sys
import subprocess

if len(sys.argv) < 2:
    print("Usage: python python_validator.py <file_path>")
    sys.exit(1)

file_path = sys.argv[1]

try:
    subprocess.run([sys.executable, "-m", "ruff", "check", file_path], check=True, capture_output=True, text=True, encoding="utf-8")
except subprocess.CalledProcessError as e:
    print(e.stdout)
    print(e.stderr)
    sys.exit(1)

# Could also add semgrep here later
print("Python validation passed.")
sys.exit(0)
